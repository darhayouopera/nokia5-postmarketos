#!/usr/bin/env python3
"""Nokia 5 (nd1) sensor service: the only owner of the Goodix sensor.
  keys    - the three bottom keys (default)
  unlock  - screen on and locked: an enrolled finger unlocks the session; the PIN keeps working
  enroll / verify - requested over D-Bus as net.reactivated.Fprint (used by GNOME Settings)"""
import glob, os, subprocess, sys, threading, time, traceback
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/usr/lib/nokia-nd1-keys'); sys.path.insert(0, HERE)
import numpy as np
from gi.repository import Gio, GLib
from gfsensor import GFSPI, grab, set_mode, BASE_MODE, FINGER_MODE
from gfkeys import Keyboard, Buttons, LEFT, MIDDLE, RIGHT, REG_STATUS, REG_MODE, KEY_MODE
from haptic import buzz
import matcher as M

DATA = '/var/lib/nd1-finger'            # root only
RUN = '/run/nd1-finger'                 # cleared by a reboot
USER, UID = 'user', 10000
THRESHOLD = 0.46                        # first session: own 0.54..0.80, others <= 0.45; enrolled thumb 0.38..0.60
STAGES = 15
MAX_FAILURES = 5
FINGERS = ['%s-%s' % (s, f) for s in ('left', 'right') for f in
           ('thumb', 'index-finger', 'middle-finger', 'ring-finger', 'little-finger')]

def log(*a):
    print(*a, flush=True)

class Store:
    def __init__(self):
        c = np.load(DATA + '/calib.npz')
        self.common, self.reference = c['common'], c['base']
        os.makedirs(DATA + '/prints', mode=0o700, exist_ok=True)
        self.load()

    def load(self):
        self.prints = {}
        for p in glob.glob(DATA + '/prints/*.npy'):
            name = os.path.basename(p)[:-4]
            if name in FINGERS:
                self.prints[name] = [M.template(M.strip(a, self.common)) for a in np.load(p)]

    def save(self, finger, images):
        fd = os.open(DATA + '/prints/%s.npy' % finger, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'wb') as f:
            np.save(f, np.array(images, np.float32))
        self.load()

    def delete(self, finger=None):
        for name in ([finger] if finger else list(self.prints)):
            if name in FINGERS and os.path.exists(DATA + '/prints/%s.npy' % name):
                os.remove(DATA + '/prints/%s.npy' % name)
        self.load()

    def best(self, image, only=None):
        s = M.strip(image, self.common)
        top = (0.0, None)
        for n, t in list(self.prints.items()):
            if only in (None, n):
                top = max(top, (M.score(s, t, THRESHOLD), n), key=lambda x: x[0])
                if top[0] >= THRESHOLD:
                    break
        return top

    def touched(self, frame, base):
        """a finger moves the background by about 2400 counts; an empty sensor by far less"""
        return np.abs(frame.astype(float)[1:, 2:] - base.astype(float)[1:, 2:]).mean() > 1000

class Sensor(threading.Thread):
    def __init__(self, store, emit):
        super().__init__(daemon=True)
        self.store, self.emit = store, emit
        self.locked, self.screen, self.session = False, True, None
        os.makedirs(RUN, mode=0o700, exist_ok=True)
        open(RUN + '/keep', 'w').close()                     # tells the sleep hook: this service survives suspend itself
        self.trusted = os.path.exists(RUN + '/trusted')     # only after one PIN unlock since boot
        self.failures = 0
        self.job = None                                     # ('enroll'|'verify', finger, serial)
        self.serial = 0
        self.base_stale = False
        self.base = np.load(RUN + '/base.npy') if os.path.exists(RUN + '/base.npy') else None
        self.keys_ready = False
        self.slept = self.asleep_total()
        self.ticked = False

    @staticmethod
    def asleep_total():
        return time.clock_gettime(time.CLOCK_BOOTTIME) - time.monotonic()

    def want(self):
        if self.asleep_total() - self.slept > 0.5:              # woke from suspend: the sensor lost its firmware
            self.slept = self.asleep_total()
            self.g.loaded, self.keys_ready = False, False
            self.serial += 1
            if self.job:
                self.job = (self.job[0], self.job[1], self.serial)
            log('resumed from suspend')
        if self.job:
            return self.job
        if self.locked and self.screen and self.trusted and self.failures < MAX_FAILURES and self.store.prints:
            return ('unlock', None, 0)
        if self.base_stale and not self.screen:
            return ('base', None, 0)
        return ('keys', None, 0)

    def request(self, kind, finger):
        self.serial += 1
        self.job = (kind, finger, self.serial)

    def run(self):
        try:
            self.g = GFSPI(4000000)
            self.kb = Keyboard()
            self.buttons = Buttons(self.kb)
            if self.base is None:
                self.take_base()
                if self.base is None:
                    self.base = self.store.reference
            log('sensor ready')
            while True:
                want = self.want()
                if want[0] != 'unlock':
                    self.ticked = False
                if want[0] != 'keys':
                    self.keys_ready = False
                    self.buttons = Buttons(self.kb)
                getattr(self, 'do_' + want[0])(want)
        except BaseException:
            traceback.print_exc()
            os._exit(1)                                     # systemd restarts the service

    def take_base(self):
        f = grab(self.g, BASE_MODE, 10)
        ref = self.store.reference.astype(float)[1:, 2:]
        if f is not None and np.abs(f.astype(float)[1:, 2:] - ref).mean() < 1000:
            self.base = f
            np.save(RUN + '/base.npy', f)
        else:
            log('background frame rejected (finger on the sensor?)')

    def do_base(self, want):
        time.sleep(1)
        if self.want() == want:
            self.take_base()
            self.base_stale = False

    def do_keys(self, want):
        g = self.g
        if not self.keys_ready:
            set_mode(g, KEY_MODE); time.sleep(0.1); g.word(REG_STATUS, 0)
            while g.r.wait_edge_events(0):
                g.r.read_edge_events()
            self.keys_ready, self.checked = True, time.monotonic()
        busy = bool(self.buttons.since)
        if g.r.wait_edge_events(0.05 if busy else 0.5):
            g.r.read_edge_events()
        now = time.monotonic()
        s = g.read(REG_STATUS, 10)
        if s[1] == 0xB0:
            for k in (LEFT, MIDDLE, RIGHT):
                if s[5] & k[0]:
                    self.buttons.raw(k, bool(s[5] & k[1]), now)
            g.word(REG_STATUS, 0)
        self.buttons.tick(now)
        if not busy and now - self.checked > 20:
            self.checked = now
            if g.rword(REG_MODE) != KEY_MODE:
                log('sensor lost its mode, restarting it')
                self.keys_ready = g.loaded = False

    def touch(self, want, armed=None, seconds=45):
        """wait for a finger; the prepared image, or None if the wish changed or nothing real arrived"""
        f = grab(self.g, FINGER_MODE, seconds, armed, cancel=lambda: self.want() != want)
        if f is None or self.want() != want or not self.store.touched(f, self.base):
            return None
        return M.prepare(self.base, f)

    def pause(self, want, seconds):
        end = time.time() + seconds
        while time.time() < end and self.want() == want:
            time.sleep(0.1)

    def do_unlock(self, want):
        image = self.touch(want, None if self.ticked else lambda: buzz(25))     # tiny tick: ready for the finger
        self.ticked = True
        if image is None:
            return
        score, finger = self.store.best(image)
        if self.want() != want:
            return
        ok = score >= THRESHOLD
        log('unlock attempt: score %.3f %s (%.1f s)' % (score, 'accepted' if ok else 'rejected', time.monotonic() - self.g.touched_at))
        if ok:
            self.failures = 0
            self.locked = False
            self.emit('unlock', self.session)
            buzz(60)
        else:
            self.failures += 1
            buzz(90, 90)
            if self.failures >= MAX_FAILURES:
                log('too many failures: PIN only until the next unlock')
                buzz(500)
            self.pause(want, 1.2)

    def do_enroll(self, want):
        _, finger, _ = want
        images = []
        self.emit('needed', True)
        while len(images) < STAGES and self.want() == want:
            image = self.touch(want)
            if image is None:
                continue
            if len(images) >= 4:
                s = M.strip(image, self.store.common)
                score = M.score(s, [M.template(M.strip(a, self.store.common)) for a in images])
                if score < 0.35:                            # does not look like the finger being enrolled
                    log('enroll: touch ignored, score %.3f' % score)
                    buzz(90, 90); self.emit('enroll', 'enroll-retry-scan', False); self.pause(want, 1.5)
                    continue
            images.append(image)
            buzz(60)
            log('enroll %s: %d of %d' % (finger, len(images), STAGES))
            if len(images) == STAGES:
                self.store.save(finger, images)
                self.emit('enroll', 'enroll-completed', True)
                buzz(60, 60)
                break
            self.emit('enroll', 'enroll-stage-passed', False)
            self.pause(want, 1.0)
        self.finish(want)

    def do_verify(self, want):
        _, finger, _ = want
        self.emit('needed', True)
        while self.want() == want:
            image = self.touch(want)
            if image is None:
                continue
            score, _ = self.store.best(image, None if finger == 'any' else finger)
            buzz(60) if score >= THRESHOLD else buzz(90, 90)
            self.emit('verify', 'verify-match' if score >= THRESHOLD else 'verify-no-match', True)
            break
        self.finish(want)

    def finish(self, want):
        self.emit('needed', False)
        while self.job == want:                             # stays claimed until EnrollStop/VerifyStop
            self.do_keys(('keys', None, 0))
        self.keys_ready = False

XML = '''<node>
 <interface name="net.reactivated.Fprint.Manager">
  <method name="GetDevices"><arg type="ao" direction="out"/></method>
  <method name="GetDefaultDevice"><arg type="o" direction="out"/></method>
 </interface>
 <interface name="net.reactivated.Fprint.Device">
  <method name="ListEnrolledFingers"><arg type="s" direction="in"/><arg type="as" direction="out"/></method>
  <method name="DeleteEnrolledFingers"><arg type="s" direction="in"/></method>
  <method name="DeleteEnrolledFingers2"/>
  <method name="DeleteEnrolledFinger"><arg type="s" direction="in"/></method>
  <method name="Claim"><arg type="s" direction="in"/></method>
  <method name="Release"/>
  <method name="VerifyStart"><arg type="s" direction="in"/></method>
  <method name="VerifyStop"/>
  <method name="EnrollStart"><arg type="s" direction="in"/></method>
  <method name="EnrollStop"/>
  <signal name="VerifyFingerSelected"><arg type="s"/></signal>
  <signal name="VerifyStatus"><arg type="s"/><arg type="b"/></signal>
  <signal name="EnrollStatus"><arg type="s"/><arg type="b"/></signal>
  <property name="name" type="s" access="read"/>
  <property name="num-enroll-stages" type="i" access="read"/>
  <property name="scan-type" type="s" access="read"/>
  <property name="finger-present" type="b" access="read"/>
  <property name="finger-needed" type="b" access="read"/>
 </interface>
</node>'''
NAME, DEVICE = 'net.reactivated.Fprint', '/net/reactivated/Fprint/Device/0'
ERR = NAME + '.Error.'
LOGIN = 'org.freedesktop.login1'

class Service:
    def __init__(self):
        self.bus = Gio.bus_get_sync(Gio.BusType.SYSTEM)
        self.claim, self.watch, self.needed = None, 0, False
        self.store = Store()
        self.sensor = Sensor(self.store, lambda *a: GLib.idle_add(self.event, *a))
        info = Gio.DBusNodeInfo.new_for_xml(XML)
        self.bus.register_object('/net/reactivated/Fprint/Manager', info.interfaces[0], self.call, None, None)
        self.bus.register_object(DEVICE, info.interfaces[1], self.call, self.prop, None)
        Gio.bus_own_name_on_connection(self.bus, NAME, Gio.BusNameOwnerFlags.NONE, None, lambda *a: log('D-Bus name lost'))
        self.poll()
        self.sensor.start()
        GLib.timeout_add(500, self.poll)

    def ask(self, dest, path, iface, method, args):
        return self.bus.call_sync(dest, path, iface, method, args, None, Gio.DBusCallFlags.NONE, 3000, None).unpack()

    def find_session(self):
        for sid, uid, _, seat, path in self.ask(LOGIN, '/org/freedesktop/login1', LOGIN + '.Manager', 'ListSessions', None)[0]:
            if uid == UID and seat == 'seat0':
                return path
        return None

    def poll(self):
        s = self.sensor
        try:
            if not s.session:
                s.session = self.find_session()
            if s.session:
                locked = self.ask(LOGIN, s.session, 'org.freedesktop.DBus.Properties', 'Get',
                                  GLib.Variant('(ss)', (LOGIN + '.Session', 'LockedHint')))[0]
                if locked != s.locked:
                    if not locked:                      # unlocked by PIN (or by us)
                        s.failures = 0
                        s.trusted = True
                        open(RUN + '/trusted', 'w').close()
                        if os.path.exists(DATA + '/pinfails'):      # the PIN may be tried again
                            os.remove(DATA + '/pinfails')
                    log('session', 'locked' if locked else 'unlocked')
                    s.locked = locked
        except GLib.Error as e:
            log('login1:', e.message); s.session = None
        screen = any(open(p).read().strip() == 'On' for p in glob.glob('/sys/class/drm/card*-DSI-*/dpms'))
        if screen != s.screen:
            log('screen', 'on' if screen else 'off')
            s.base_stale = s.base_stale or not screen
            s.screen = screen
        if s.job and s.job[0] == 'enroll':
            self.hide_keyboard()
        return True

    def hide_keyboard(self):
        """the Users page behind the enrolment dialog keeps calling up the on-screen keyboard"""
        bus = 'unix:path=/run/user/%d/bus' % UID
        subprocess.Popen(['gdbus', 'call', '--session', '--timeout', '2', '--dest', 'sm.puri.OSK0', '--object-path',
                          '/sm/puri/OSK0', '--method', 'sm.puri.OSK0.SetVisible', 'false'], user=UID, group=UID,
                         extra_groups=[], env={'DBUS_SESSION_BUS_ADDRESS': bus, 'PATH': '/usr/bin:/bin'},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # events from the sensor thread, delivered in the main loop
    def event(self, kind, *a):
        if kind == 'unlock':
            try:
                self.ask(LOGIN, '/org/freedesktop/login1', LOGIN + '.Manager', 'UnlockSession',
                         GLib.Variant('(s)', (self.ask(LOGIN, a[0], 'org.freedesktop.DBus.Properties', 'Get',
                                       GLib.Variant('(ss)', (LOGIN + '.Session', 'Id')))[0],)))
            except GLib.Error as e:
                log('unlock failed:', e.message)
        elif kind == 'needed':
            self.needed = a[0]
            self.bus.emit_signal(None, DEVICE, 'org.freedesktop.DBus.Properties', 'PropertiesChanged', GLib.Variant(
                '(sa{sv}as)', (NAME + '.Device', {'finger-needed': GLib.Variant('b', a[0])}, [])))
        elif self.claim:
            self.bus.emit_signal(self.claim, DEVICE, NAME + '.Device',
                                 'EnrollStatus' if kind == 'enroll' else 'VerifyStatus', GLib.Variant('(sb)', a))
        return False

    def prop(self, bus, sender, path, iface, key):
        return {'name': GLib.Variant('s', 'Goodix (Nokia 5)'), 'num-enroll-stages': GLib.Variant('i', STAGES),
                'scan-type': GLib.Variant('s', 'press'), 'finger-present': GLib.Variant('b', False),
                'finger-needed': GLib.Variant('b', self.needed)}[key]

    def release(self, *a):
        self.sensor.job = None
        self.claim = None
        if self.watch:
            Gio.bus_unwatch_name(self.watch); self.watch = 0

    def authorized(self, sender, inv, then):
        """changing the stored fingers asks for the PIN (polkit)"""
        def done(bus, res):
            try:
                ok = bus.call_finish(res).unpack()[0][0]
            except GLib.Error as e:
                log('polkit:', e.message); ok = False
            if ok:
                then()
            else:
                inv.return_dbus_error(ERR + 'PermissionDenied', 'not authorised')
        self.bus.call('org.freedesktop.PolicyKit1', '/org/freedesktop/PolicyKit1/Authority',
                      'org.freedesktop.PolicyKit1.Authority', 'CheckAuthorization',
                      GLib.Variant('((sa{sv})sa{ss}us)', (('system-bus-name', {'name': GLib.Variant('s', sender)}),
                                                         'ru.nd1.finger.manage', {}, 1, '')),
                      None, Gio.DBusCallFlags.NONE, 120000, None, done)

    def call(self, bus, sender, path, iface, method, params, inv):
        a = params.unpack()
        ok = lambda v=None: inv.return_value(v)
        fail = lambda e, text='': inv.return_dbus_error(ERR + e, text or e)
        if method == 'GetDevices':
            return ok(GLib.Variant('(ao)', ([DEVICE],)))
        if method == 'GetDefaultDevice':
            return ok(GLib.Variant('(o)', (DEVICE,)))
        if method in ('ListEnrolledFingers', 'DeleteEnrolledFingers', 'Claim') and a[0] not in ('', USER):
            return fail('PermissionDenied')
        if method == 'ListEnrolledFingers':
            names = sorted(self.store.prints)
            return ok(GLib.Variant('(as)', (names,))) if names else fail('NoEnrolledPrints')
        if method == 'Claim':
            if self.claim and self.claim != sender:
                return fail('AlreadyInUse')
            self.release()
            self.claim = sender
            self.watch = Gio.bus_watch_name_on_connection(self.bus, sender, Gio.BusNameWatcherFlags.NONE,
                                                          None, self.release)
            return ok()
        if method == 'DeleteEnrolledFingers':
            return self.authorized(sender, inv, lambda: (self.store.delete(), ok()))
        if self.claim != sender:
            return fail('ClaimDevice')
        if method == 'Release':
            self.release(); return ok()
        if method in ('EnrollStop', 'VerifyStop'):
            if not self.sensor.job:
                return fail('NoActionInProgress')
            self.sensor.job = None; return ok()
        if method == 'DeleteEnrolledFingers2':
            return self.authorized(sender, inv, lambda: (self.store.delete(), ok()))
        if method == 'DeleteEnrolledFinger':
            if a[0] not in self.store.prints:
                return fail('NoEnrolledPrints')
            return self.authorized(sender, inv, lambda: (self.store.delete(a[0]), ok()))
        if self.sensor.job:
            return fail('AlreadyInUse')
        if method == 'EnrollStart':
            if a[0] not in FINGERS:
                return fail('InvalidFingername')
            return self.authorized(sender, inv, lambda: (self.sensor.request('enroll', a[0]), ok()))
        if method == 'VerifyStart':
            if not self.store.prints:
                return fail('NoEnrolledPrints')
            self.sensor.request('verify', a[0] if a[0] in FINGERS else 'any')
            return ok()

if __name__ == '__main__':
    service = Service()
    GLib.MainLoop().run()
