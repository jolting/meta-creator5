#!/usr/bin/env python3
"""Plugins on the Creator 5 (docs/creator5/plugins.md): its Klipper config
and the plugin manager on its device.json, no printer needed.

- Config: the plugin manager is Kiln's core kiln.cfg's [kiln_plugins]
  (never [ad5x_plugins]), with plugins-active.cfg included right after
  it, last in that file; printer.cfg includes kiln.cfg after creator5.cfg
  and the hardware found at start, before unit.cfg; creator5.cfg has no
  plugin manager section of its own (two would clash); the plugin
  manager's own config reader finds the section through kiln.cfg.
- The plugin manager (tools/plugin_harness.py) on the Creator 5's
  device.json and the feature registry, made from
  buildroot/board/creator5/device.toml by kiln_device.py as the build
  does, with the image's shipped plugins and plugin catalog:
  - the catalog plugins sorted for this printer: notify, obico and
    timelapse fit; the IFS plugins (happy-hare, afc) and the AD5X's own
    are for another printer, and INSTALL_PLUGIN refuses them;
  - the shipped plugins nopoop, bambufy-compat, recommend and
    nozzle-guard are the AD5X's: ENABLE_PLUGIN refuses them, FORCE=1
    turns on all but nozzle-guard, which needs the bed weighing board
    (probe.load_cell), FORCE=1 or not;
  - zmod-compat (1.7.0, PR #125) is for both printers: it turns on, and
    only its Creator 5 part (creator5.cfg, tool.multi) is loaded;
  - a plugin for any printer ("*") or for the Creator 5 is turned on and
    loaded, its extras too; one for any printer that needs filament.ifs
    is refused; a legacy plugin (no devices) needs FORCE=1;
  - a plugin that drives the IFS (owns_ifs) is refused (the IFS never
    answers as Klipper here);
  - the same image's plugins on the AD5X (no device.json): every one
    fits, as before.

usage: python3 tools/test_plugins_creator5.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import plugin_harness as kiln  # noqa: E402

ad5x_plugins = kiln.ad5x_plugins
C5_CFG = os.path.join(ROOT, "klipper", "creator5", "creator5.cfg")
C5_TOML = os.path.join(ROOT, "buildroot", "board", "creator5", "device.toml")
KILN_DEVICE = os.path.join(ROOT, "buildroot", "board", "common",
                           "kiln_device.py")
SHIPPED = os.path.join(ROOT, "klipper", "plugins")
CATALOG = os.path.join(ROOT, "klipper", "plugin-catalog.json")
C5_PRINTER = os.path.join(ROOT, "klipper", "creator5", "printer.cfg")
KILN_CFG = os.path.join(ROOT, "klipper", "common", "kiln.cfg")
INSTALLED_CFG = "/usr/share/kiln/klipper/creator5/creator5.cfg"
INSTALLED_KILN = "/usr/share/kiln/klipper/kiln.cfg"

# zmod-compat before bambufy-compat, which needs it
AD5X_SHIPPED = ["zmod-compat", "bambufy-compat", "nopoop", "recommend"]
# The AD5X's alone: zmod-compat has a Creator 5 part since 1.7.0
AD5X_ONLY = [n for n in AD5X_SHIPPED if n != "zmod-compat"]
FIT = ["notify", "obico", "timelapse"]
IFS_PLUGINS = ["afc", "happy-hare"]

fails = 0


def check(name, cond, detail=""):
    global fails
    print("%s %s" % ("ok  " if cond else "FAIL", name))
    if not cond and detail:
        print("     " + str(detail).replace("\n", "\n     "))
    fails += not cond


def heads_of(path):
    with open(path) as f:
        return [ln.strip() for ln in f.read().splitlines()
                if ln.startswith("[")]


def test_config():
    heads = heads_of(C5_CFG)
    check("config: creator5.cfg has no plugin manager section",
          "[kiln_plugins]" not in heads and "[ad5x_plugins]" not in heads)
    kheads = heads_of(KILN_CFG)
    inc = "[include /home/klipper/printer_data/config/plugins-activ[e].cfg]"
    # [kiln_nozzle] with its nozzle.cfg include sits between them; on the
    # Creator 5 ([extruder1]) SET_NOZZLE_SIZE refuses, so no nozzle.cfg
    check("config: kiln.cfg has [kiln_plugins], plugins-active.cfg last",
          kheads[0] == "[kiln_plugins]" and kheads[-1] == inc
          and "[ad5x_plugins]" not in kheads, kheads)
    pheads = heads_of(C5_PRINTER)
    want = ["[include %s]" % INSTALLED_CFG, "[include /run/kiln/klipper/*.cfg]",
            "[include %s]" % INSTALLED_KILN, "[include unit.cfg]"]
    check("config: printer.cfg includes kiln.cfg after creator5.cfg and "
          "the hardware found at start, before unit.cfg",
          [h for h in pheads if h.startswith("[include")] == want, pheads)
    sections = ad5x_plugins.read_config_sections(KILN_CFG)[0]
    check("config: the plugin manager's reader finds [kiln_plugins]",
          "kiln_plugins" in sections and "ad5x_plugins" not in sections,
          sorted(sections))
    check("config: the plugin manager finds its device files there "
          "(the defaults)",
          ad5x_plugins.config_device_files(KILN_CFG) == (
              ad5x_plugins.DEVICE_JSON, ad5x_plugins.DEVICE_FEATURES,
              ad5x_plugins.FEATURES_FILE))
    with open(os.path.join(ROOT, "klipper", "common", "extras", "kiln_plugins.py")) as f:  # noqa: E501
        check("config: [kiln_plugins] is the plugin manager's module",
              "from .ad5x_plugins import load_config" in f.read())


def device_files(tmp):
    dev = os.path.join(tmp, "device.json")
    feats = os.path.join(tmp, "features.json")
    for args, out in ((["json", C5_TOML], dev), (["features"], feats)):
        p = subprocess.run([sys.executable, KILN_DEVICE] + args,
                           capture_output=True, text=True, check=True)
        with open(out, "w") as f:
            f.write(p.stdout)
    # the runtime features as the Pro's probe answers them (no chamber
    # heater on the tested unit)
    run = os.path.join(tmp, "device-features.json")
    with open(run, "w") as f:
        json.dump({"chamber.heater": False, "chamber.door": True,
                   "fan.exhaust": False, "fan.circulation": False,
                   "light.chamber": True}, f)
    return dev, run, feats


def rig(tmp, c5=True):
    r = kiln.Rig(tmp)
    shutil.rmtree(r.shipped)
    shutil.copytree(SHIPPED, r.shipped)
    shutil.copy(CATALOG, os.path.join(tmp, "catalog.json"))
    if c5:
        r.device_file, r.device_features_file, r.features_file = \
            device_files(tmp)
    return r


def status(r):
    return r.mod.get_status(0.)


def make(r, name, meta, cfg="", extras=None):
    base = dict({"name": name, "version": "1.0.0", "description": name,
                 "requires_os": "1.22"}, **meta)
    kiln.make_plugin(r.user, name, base, cfg=cfg, extras=extras)


def test_creator5(tmp):
    r = rig(tmp).start()
    st = status(r)
    check("C5: the plugin manager sees the Creator 5",
          st["device"]["id"] == "creator5" and not st["device"]["ad5x"]
          and "flashforge,creator5" in st["device"]["compatible"],
          st["device"])
    cat = st["catalog"]
    for n in FIT:
        check("C5: catalog %s fits this printer" % n,
              cat.get(n, {}).get("group") == "fits", cat.get(n))
    for n in IFS_PLUGINS:
        check("C5: catalog %s is for another printer" % n,
              cat.get(n, {}).get("group") == "other", cat.get(n))
        res = r.gc("INSTALL_PLUGIN", NAME=n)
        check("C5: INSTALL_PLUGIN %s refused" % n,
              res.startswith("error") and "AD5X" in res, res)
    for n in AD5X_ONLY:
        res = r.gc("ENABLE_PLUGIN", NAME=n, RESTART="0")
        check("C5: ENABLE_PLUGIN %s refused (the AD5X's)" % n,
              res.startswith("error") and n not in r.enabled(), res)
    res = r.gc("ENABLE_PLUGIN", NAME="zmod-compat", RESTART="0")
    check("C5: ENABLE_PLUGIN zmod-compat (its Creator 5 part)",
          res == "ok" and "zmod-compat" in r.enabled(), res)
    r.start()
    with open(os.path.join(r.cfgdir, "plugins-active.cfg")) as f:
        active = f.read()
    check("C5: zmod-compat's creator5.cfg loaded, not its ad5x.cfg",
          "/zmod-compat/creator5.cfg]" in active
          and "/zmod-compat/ad5x.cfg]" not in active, active)
    r.gc("DISABLE_PLUGIN", NAME="zmod-compat", RESTART="0")
    res = r.gc("ENABLE_PLUGIN", NAME="nozzle-guard", RESTART="0", FORCE="1")
    check("C5: nozzle-guard refused with FORCE=1 too (probe.load_cell)",
          res.startswith("error") and "probe.load_cell" in res
          and "nozzle-guard" not in r.enabled(), res)
    res = r.gc("ENABLE_PLUGIN", NAME="recommend", RESTART="0", FORCE="1")
    check("C5: FORCE=1 turns on an AD5X plugin its owner confirms",
          res == "ok" and "recommend" in r.enabled(), res)
    r.gc("DISABLE_PLUGIN", NAME="recommend", RESTART="0")

    # plugins of the owner's: any printer, the Creator 5, an IFS need
    make(r, "anyprinter", {"devices": ["*"], "hardware": ["camera"]},
         cfg="[anyprinter_mod]\n",
         extras={"anyprinter_mod.py":
                 "class M:\n    def __init__(self, config):\n"
                 "        self.name = config.get_name()\n"
                 "def load_config(config):\n    return M(config)\n"})
    make(r, "forc5", {"devices": ["flashforge,creator5"]})
    make(r, "needsifs", {"devices": ["*"], "hardware": ["filament.ifs"]})
    make(r, "legacy", {"requires_os": "1.3"})
    make(r, "drivesifs", {"devices": ["*"], "owns_ifs": True})
    r.start()
    for n in ("anyprinter", "forc5"):
        res = r.gc("ENABLE_PLUGIN", NAME=n, RESTART="0")
        check("C5: ENABLE_PLUGIN %s" % n, res == "ok" and n in r.enabled(),
              res)
    res = r.gc("ENABLE_PLUGIN", NAME="drivesifs", RESTART="0", FORCE="1")
    check("C5: a plugin that drives the IFS refused (no IFS on Klipper)",
          res.startswith("error") and "drives the IFS" in res
          and "drivesifs" not in r.enabled(), res)
    res = r.gc("ENABLE_PLUGIN", NAME="needsifs", RESTART="0", FORCE="1")
    check("C5: a plugin that needs filament.ifs refused, FORCE=1 too",
          res.startswith("error") and "needsifs" not in r.enabled(), res)
    res = r.gc("ENABLE_PLUGIN", NAME="legacy", RESTART="0")
    check("C5: a legacy plugin needs FORCE=1",
          res.startswith("error") and "legacy" not in r.enabled(), res)
    res = r.gc("ENABLE_PLUGIN", NAME="legacy", RESTART="0", FORCE="1")
    check("C5: a legacy plugin with FORCE=1",
          res == "ok" and "legacy" in r.enabled(), res)
    r.sections = {"anyprinter_mod": {}}
    r.start()
    check("C5: the plugin's extras loaded",
          "anyprinter_mod" in r.printer.objects, sorted(r.printer.objects))
    with open(os.path.join(r.cfgdir, "plugins-active.cfg")) as f:
        active = f.read()
    check("C5: plugins-active.cfg has the three plugins, no warning",
          all("/%s/plugi[n].cfg]" % n in active
              for n in ("anyprinter", "forc5", "legacy"))
          and "# skipped" not in active and not status(r)["warnings"],
          active + "\n" + repr(status(r)["warnings"]))


def test_ad5x(tmp):
    r = rig(tmp, c5=False).start()
    st = status(r)
    check("AD5X: no device.json is the AD5X", st["device"]["ad5x"],
          st["device"])
    groups = {n: e.get("group") for n, e in st["catalog"].items()}
    check("AD5X: every catalog plugin fits",
          set(groups.values()) <= {"fits", None}, groups)
    for n in AD5X_SHIPPED:
        res = r.gc("ENABLE_PLUGIN", NAME=n, RESTART="0")
        check("AD5X: ENABLE_PLUGIN %s" % n, res == "ok", res)


def main():
    tmp = tempfile.mkdtemp(prefix="kiln-plugins-c5-")
    try:
        test_config()
        test_creator5(os.path.join(tmp, "c5"))
        test_ad5x(os.path.join(tmp, "ad5x"))
    finally:
        shutil.rmtree(tmp)
    print("%d failed" % fails if fails else "all passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
