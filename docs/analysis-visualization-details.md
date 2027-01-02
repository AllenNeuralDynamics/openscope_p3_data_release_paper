# Analysis and visualization details

This document records display parameters, quality-control settings, and
session-specific summaries supporting the manuscript's data analysis and
visualization methods. Source assets and checksums are recorded in the
associated provenance files under [`figure_sources/data`](../figure_sources/data/).

## Representative recording displays

The Neuropixels view shows 100 ms of calibrated, unaveraged 30 kHz voltage from
96 regularly spaced contacts in the raw AP acquisition stream supplied to spike
sorting. The AP samples are not median-corrected, so common-mode fluctuations
remain visible as vertical stripes; the extraction view overlays sorted spikes
on common-mode-corrected AP voltage.
The interactive view lists sampled areas, CCF regions, and layers.

Mesoscope views use unprocessed 512 × 512 ScanImage frames. Static stills are
independently stretched to their 1st–99.5th max-channel percentiles and shown in
grayscale; interactive contrast uses black-referenced gain.

SLAP2 acquisition overviews use reference-stack maximum projections at 91 µm
(DMD1) and 123.75 µm (DMD2) below pia. Projections are downsampled by two and
scaled between the 1st and 99.8th percentiles with gamma 0.6. Six raster-region
masks per plane mark the acquisition bands, not fluorescence intensity or
extracted-source segmentation. Projection and mask are transposed together to
native acquisition orientation and blank reference padding is cropped. The bands
contain every displayed raw-sample location across all 60 frames of each committed
raw movie and agree with the acquisition-plan pixel-replacement maps.

Interactive SLAP2 views map native sparse detector samples onto acquisition-plan
superpixels and reduce the 1280 × 800 raster to 640 × 400 lossless grayscale
frames by 2× spatial maximum pooling, with the fast-scanning x axis horizontal.
Each displayed frame comes from one acquisition cycle; unsampled pixels are black,
with no structural reference or temporally averaged image blended into the raw
signal. Channels are displayed separately at the 1st–99.5th percentiles per clip.
Microscopy playback uses elapsed time within each four-second excerpt. Raw pixels
are shown without segmentation overlays because raw and registered images occupy
different coordinate systems.

The imaging extraction panels show the complete NWB segmentation over registered
reference images. The SLAP2 DMD1 somatic band uses the saved user-drawn `soma`
ROI, verified against the processing-summary mask. Static activity traces use ten
activity-bearing filters sampled evenly across filter order. Traces span 12 s
for Neuropixels and 30 s for imaging; SLAP2 trace samples are approximately
200 Hz. White bars denote 20 ms and 1000 µm for Neuropixels and 50 µm for
mesoscope and 25 µm for SLAP2.

Behavioral running metrics use 50 ms bins with negative velocity set to zero.
SLAP2 encoder conversion uses 8192 counts/revolution, an 8.255 cm disc radius,
and a 2/3 effective running radius. Camera images are independently scaled using
their 1st–99th luminance percentiles and bounded gamma that maps median luminance
to 35%; exact parameters are retained in provenance. For Neuropixels and mesoscope,
NWB running speed and stimulus rows share the sync-file clock with 100 kHz camera
exposure/readout edges; reported dropped frames are removed before mapping to MP4
presentation time. SLAP2 camera frames use per-frame Harp timestamps on the
acquisition clock.

## Registered movie excerpts

Mesoscope excerpts use motion-corrected, decrosstalked HDF5 movies; extraction
checks ROI masks, frame counts, and initial trace values against the pinned NWB
files. SLAP2 excerpts use registered 80 Hz TIFF movies and saved alignment
records; processing-summary mean images are checked against NWB reference images,
including missing pixels. Green-channel TIFF frames are transposed to source-mask
display coordinates.

Four-second excerpts are lossless WebP sprite sheets, downsampled spatially by two
and contrast-scaled to the 1st and 99.5th percentiles across the excerpt.
Mesoscope retains each recorded frame; SLAP2 samples the registered movie at
10 Hz. The movie and activity inspectors show separate elapsed-time windows.
Source identities, frame indices, timing, transforms, and decoded-frame and
sprite checksums are retained in the movie manifest.

## Pupil and running event summaries

Context and control events use matching stimulus-table rows. Standard-oddball
events are matched to the same physical event in both repeats of standard control
C1, sequence events to sequential control C2, duration events to the same delay
or omission in jitter control C3, and sensorimotor events to the same motor event
in open-loop control C4. Duration baselines use the interval from row i−2
`stop_time` to row i−1 `start_time`; other context-specific baselines are described
in the manuscript. Scalar responses use `start_time` through `stop_time`, except
for duration responses, which use 0.343 s through 0.343 s plus the row's `Delay`
relative to `start_time`.

Pupil area is masked during likely blinks with 100 ms padding; nonfinite and
nonpositive ellipse fits are rejected. Isolated one- to three-sample outliers
above three rolling standard deviations in a 3 s window are linearly interpolated.
Pupil percent changes use each trial's median baseline. Running comes from NWB
processed speed in cm/s; negative velocities are set to zero, and baseline changes
subtract each trial's mean baseline speed. Non-increasing running timestamps are
discarded only when they comprise at most 0.1% of the source series.

Individual traces show mean ±1 SEM across valid trials, with repeated sessions
combined within mouse. Mouse 830846's duration running panel is unavailable because
its NWB lacks processed running; SLAP2 duration pupil responses are unavailable
because each event or control retained fewer than three valid trials or less
than 10% of presented trials after pupil quality control.

## Sensorimotor running inclusion

Forward speed is taken from the NWB processed running series at 60 Hz. Block
statistics span the complete sensorimotor block, and block running fractions
use a strict comparison. The saved summaries have median block mean speeds of
1.57 cm/s overall, 2.35 cm/s for mesoscope, and 1.00 cm/s for Neuropixels.

At the 5 cm/s gate, mesoscope session 843000 retains 35, 34, 35, and 35 trials
across the four event types. Neuropixels 848387 retains 137 of 140 trials, with
33 in its weakest event type; 830794 retains 124, with 29 in its weakest event
type. Session 830846 averages 1.12 cm/s, has a median of 0.00 cm/s, and retains
2, 4, 4, and 4 trials. Availability is per event type: 832691 falls below the
minimum only for motor halt, while 830849 falls below it for motor omission and
the 45° change. Matched open-loop control contains eight trials per mismatch type
(32 total). SLAP2 is excluded from this NWB-based summary because its running
data requires calibration and stimulus alignment of Harp encoder files.
