#!/usr/bin/env python3
"""Adapt the generated panel driver (newer API) to kernel 7.1.3: no devm_drm_panel_add."""
p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/22-display.sh'
t = open(p, newline='').read()
if 'panel-api.py' not in t:
    t = t.replace('\ncp $src $B/', '\npython3 -I $B/panel-api.py $src\ncp $src $B/', 1)
    open(p, 'w', newline='').write(t)
open('/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/panel-api.py', 'w').write('''import sys
p = sys.argv[1]
t = open(p).read()
def once(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)
once("""	ret = devm_drm_panel_add(dev, &ctx->panel);
	if (ret)
		return ret;

	return devm_mipi_dsi_attach(dev, dsi);
}""", """	drm_panel_add(&ctx->panel);

	ret = devm_mipi_dsi_attach(dev, dsi);
	if (ret)
		drm_panel_remove(&ctx->panel);

	return ret;
}

static void mdss_dsi_nt35521s_remove(struct mipi_dsi_device *dsi)
{
	struct mdss_dsi_nt35521s *ctx = mipi_dsi_get_drvdata(dsi);

	drm_panel_remove(&ctx->panel);
}""")
once(".probe = mdss_dsi_nt35521s_probe,", ".probe = mdss_dsi_nt35521s_probe,\\n\\t.remove = mdss_dsi_nt35521s_remove,")
open(p, "w").write(t)
''')
