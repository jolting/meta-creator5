# Flashforge Creator 5

## Unreleased

- **Measure the nozzle heights again if you set them with "Bed sensor" in the setup.** That way saved every nozzle 0.085 mm too low. It's fixed, but the heights already saved stay as they are. The Calibration page's Nozzle heights was right.
- **Abort works within seconds** in the bowl measurement and in Motor ripple. Both ran on to their end before, and the bowl's values were still saved.
- **A print that uses a tool without a measured height is refused**, whichever tool it is. Only the first tool was checked.
- **Prints that were lost or hit a part, fixed:** the head travels above finished parts when printing by object, excluding an object no longer ends a print with several tools, and RESUME after a clog or an empty spool watches the filament again. A tool change by hand that is refused during a pause no longer mixes up which object is skipped.
- **Clearing the Z offset in Mainsail during a print no longer drives the nozzle into the part.** It takes away the Z adjust only.
- **A Z adjust made during a print stays with its tool until the print ends.** It was lost at the next tool change.
- **Filament commands** heat to the material's temperature, not to what the tool was last heated to.
- **The paper test can raise a nozzle height**, not only lower it.
- **An install from the USB stick also installs the recovery system.** It saves Flashforge's system first. Without it a new owner had no way to update.
- **Reboot, Shutdown and the service buttons work** on the touch screen and in Fluidd.
