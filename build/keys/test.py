import sys, time; sys.path.insert(0, '/usr/lib/nokia-nd1-keys')
import gfkeys
g = gfkeys.GF(); gfkeys.start(g); print('ready', flush=True)
end = time.time() + 1
n = 0
t0 = time.process_time(); w = time.time()
for _ in range(20): g.read(0x836, 10)
print('one status read: %.1f ms' % ((time.time() - w) / 20 * 1000))
g.off()
