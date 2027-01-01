# Flashforge Creator 5

## Unreleased

- **Measure the nozzle heights again if you set them with "Bed sensor" in the setup.** That way saved every nozzle 0.085 mm too low. It's fixed, but the heights already saved stay as they are. The Calibration page's Nozzle heights was right.
- **Abort works within seconds** in the bowl measurement and in Motor ripple. Both ran on to their end before, and the bowl's values were still saved.
- **A print that uses a tool without a measured height is refused**, whichever tool it is. Only the first tool was checked.
