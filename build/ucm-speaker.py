#!/usr/bin/env python3
"""Add the loudspeaker (TFA9891 on Quaternary MI2S) to the Nokia 5 UCM profile."""
import re, shutil
p = '/usr/share/alsa/ucm2/Nokia/nd1/HiFi.conf'
s = open(p).read()
if '"Speaker"' in s:
    raise SystemExit('already present')
shutil.copy(p, '/root/nd1-boot-backup/handmade/HiFi.conf.no-speaker')
pri = "\t\tcset \"name='PRI_MI2S_RX Audio Mixer MultiMedia1' %d\"\n"
# the codec route moves from the verb into the codec outputs, so that the speaker can use another port
for v in (1, 0):
    assert pri % v in s
    s = s.replace(pri % v, '')
for dev in ('Earpiece', 'Headphones'):
    a = s.index('SectionDevice."%s"' % dev)
    v = s.index('\tValue {', a)
    add = ('\tEnableSequence [\n' + pri % 1 + '\t]\n\tDisableSequence [\n' + pri % 0 + '\t]\n\n')
    s = s[:v] + add + s[v:]
    block = s[a:s.index('\n}\n', a)]
    s = s.replace(block, block.replace('ConflictingDevice [\n', 'ConflictingDevice [\n\t\t"Speaker"\n', 1))
speaker = '''SectionDevice."Speaker" {
	Comment "Speaker playback"

	ConflictingDevice [
		"Earpiece"
		"Headphones"
	]

	EnableSequence [
		cset "name='Speaker Amp Amp Input' Left"
		cset "name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 1"
	]
	DisableSequence [
		cset "name='QUAT_MI2S_RX Audio Mixer MultiMedia1' 0"
	]

	Value {
		PlaybackPCM "hw:${CardId},0"
		PlaybackPriority 200
		PlaybackChannels 1
	}
}

'''
k = s.index('SectionDevice."Earpiece"')
s = s[:k] + speaker + s[k:]
open(p, 'w').write(s)
shutil.copy(p, '/root/nd1-boot-backup/handmade/HiFi.conf')
print('written')
