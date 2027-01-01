# Flashforge Creator 5

## Unreleased

- **Room for your hands in the calibrations:** the arm moves away from the docks before you look at or clean a nozzle, and the bed goes well down before the build plate comes off or goes on.
- **The front door and the lid each have their own setting** (Creator 5 Pro): nothing, a message and a beep (as before), pause the print, pause in place, or stop the printer. On the screen: Settings > Safety & Alerts. It runs in the printer's software and is no substitute for a protective device.
- **Stop is heard at once in calibrations** started on the screen, and a tool's filament set there reaches Kiln.
- **A print whose second layer is cooler** prints every tool at that temperature.
- **RESUME after one that failed on its way** purges at the purge spot. Before, it could purge over the part.
- **The install stick works after a return to Flashforge firmware**, also when Flashforge's own update came in between.
- **Measure the nozzle heights again if you set them with "Bed sensor" in the setup.** That way saved every nozzle 0.085 mm too low. It's fixed, but the heights already saved stay as they are. The Calibration page's Nozzle heights was right.
- **Abort works within seconds** in the bowl measurement and in Motor ripple. Both ran on to their end before, and the bowl's values were still saved.
- **A print that uses a tool without a measured height is refused**, whichever tool it is. Only the first tool was checked.
- **Prints that were lost or hit a part, fixed:** the head travels above finished parts when printing by object, excluding an object no longer ends a print with several tools, and RESUME after a clog or an empty spool watches the filament again.
- **Clearing the Z offset in Mainsail during a print no longer drives the nozzle into the part.** It takes away the Z adjust only.
- **A Z adjust made during a print stays with its tool until the print ends.** It was lost at the next tool change.
- **Filament commands** heat to the material's temperature, not to what the tool was last heated to.
- **The paper test can raise a nozzle height**, not only lower it.
- **An install from the USB stick also installs the recovery system.** It saves Flashforge's system first. Without it a new owner had no way to update.
- **Reboot, Shutdown and the service buttons work** on the touch screen and in Fluidd.
