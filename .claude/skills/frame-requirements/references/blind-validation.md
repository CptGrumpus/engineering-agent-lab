# Blind validation against test data

Detail for `frame-requirements` step 6a: the rules for keeping test data sealed until predictions are written,
and for using it after a blind comparison. Each rule names the study that taught it (mostly study 7, the
Prius motor against ORNL's measurements). Moved here unchanged from SKILL.md on 2026-12-05.


When test data exists for the comparison (study 7: ORNL's Prius measurements), keep it sealed until every
prediction is written into a case file.

- Read reports that mix design data and test data by **whitelist**: print only lines matching design terms, with
  numbers masked unless they are what you need. A blacklist of performance words leaks: table values sit on their
  own lines and labels are abbreviations (study 7 saw ORNL model results this way, and recorded it).
- Render only the figure you need, cropped to its image block; check what else shares the page.
- Material properties measured by the same lab are a judgement call for the user, not for you.
- Keep a protocol log (what was opened, when, why) and declare any prior knowledge in the case headers. Take every
  time from the clock (`date`), never from memory: study 7's revision log carried two times 15-25 min ahead of the
  clock until they were corrected, and a third because `date` ran in the same command that wrote the entry. Run
  `date` on its own first, read it, then write.
- Agree the validation limits before the data is seen; after that, any change is a documented revision.
- Agree how the data will be read at the same time: line-to-line or phase, peak or rms, which table or figure, what
  temperature. Test reports often don't say (study 7: the back-EMF and locked-rotor tables state neither, and the
  torque comparison swings from +7 % to +60 % on the current convention).
- Give each prediction a band from its largest input uncertainties, and check the agreed limit is reachable with it.
  Study 7 bracketed inputs that hardly mattered (lamination grade, 0.13 %) and carried none of the one that did: two
  sources gave the magnet's remanence as 1.24 and 1.12 T (11 % in back-EMF). The blind back-EMF missed by 24 %; a band
  would have shown before the data that a 5 % limit was a gamble.
- When sources conflict, carry both until the data decides; don't pick one and explain the other away ("probably a
  hot value" was never checked).
- Compare the statistic the test reports, not the one the model prints by default. ORNL's locked-rotor torque is
  the largest over shaft angle, ripple included; the model's MTPA torque is a mean. At 50 A the model's mean read +4 %
  and its emulated maximum +17.5 %; comparing the mean with the maximum also produced a false "ORNL's tests disagree"
  diagnosis (study 7, 2026-11-23, withdrawn). Emulate the test's procedure from the model's saved data
  (scripts/motor_locked_rotor.py) before reading any difference.
- When paired quantities miss in opposite directions (study 7: Ld -10.6 %, Lq +10 %), no convention or scale factor
  can be the cause; split them into the mean and the difference (mean +4.3 %, saliency term +22.7 %) and ask what
  changes only the difference. If the answer is in how the test was made and the client documents do not say, it is
  a client question, not a model revision (scripts/motor_inductance_frame.py).
- Check that a hand estimate's simplifications hold across the whole band, not only at its nominal point. Study G's
  Rayleigh estimate (17/35 of the shaft mass at mid-span, the factor for a simply supported mode shape) matched ROSS
  within 0.2 % on stiff bearings but ran 2 % high on soft ones: with soft bearings the shaft also translates, so more
  of its mass takes part. A case right at a limit (60 mm, margin 14.3 % against 15) is where that 2 % decides the
  verdict: widen the band at the soft end or run that corner before predicting its side of the limit.
- Predict the quantity that is measured. A loss model that leaves terms out by design (mechanical, inverter
  harmonics) gives an upper bound, not a prediction of a measured efficiency: estimate the missing terms, or set the
  limit with them in mind (study 7: 5.2 points high against a 2-point limit).
- Predict a bracket from what the measured quantity is referenced to. When the metric counts from a station where
  the inflow is matched, an unstated upstream input acts only through what changes after that station. The step's
  side-wall layers a third as thick at the step gave 88 % of the recovery drop, against a predicted 60-85 %: the
  recovery counts from -4 H, where both runs matched the stated speed, and the side-wall displacement thickness grew
  by about the same 1.1 mm from there to 30 H at either inflow (study 19 part 3, 2026-11-28).
- Internal checks verify the solver on your inputs, not the inputs: study 7 passed every one (power balance, winding
  theory, mesh studies) with the magnet flux 24 % high.
- After a blind miss, keep the verdict on the record. Test data used to diagnose or calibrate stops being evidence;
  validate the revision on quantities that weren't used (calibrate one, predict the rest).
- When two explanations both fit the calibration, choose between them with the cheapest routine measurement that
  separates them (resistance, inductance, a tap test), not with the next high-value test. Study 7 first chose with
  the locked-rotor torque: a weak discriminator (8.7 % against 10.7 % rms error) that then stopped being evidence. A
  turns error scales resistance and inductance by k^2 and a magnet error does not, so the static inductances separate
  them by 35 % (the user asked whether a contract job would even have the torque data; often it would not).
- After a calibration, re-run every design verdict that depends on the calibrated quantity before reporting it. Study 7's
  rated-power requirement (50 kW to 6000 rpm) passed with the blind model (58.6 kW) and failed with the calibrated
  magnets (48.0 kW): less magnet flux, less field-weakening torque per ampere. I had predicted the opposite from
  voltage headroom; check the sign with the torque equation, not intuition.
- In field weakening the voltage limit, not the magnets, sets the stator flux, so a weaker magnet barely changes the
  iron loss there. Study 7's revision 5 (back-EMF 4.6 % lower) was predicted to gain up to 0.3 point at light load
  above 3000 rpm from less iron loss; iron loss moved 0.1-1 %, and the 15 % higher measured resistance plus 2-4 %
  more current won (-0.04 to -0.40 point). Predict a map change from its loss split (copper against iron at that
  point, and which one the change touches), not from the flux alone.
- Transcribe a test table before reasoning from it: run-together PDF text puts a frequency column where the voltage
  should be (study 7, caught before scoring).
- Audit every column of a transcription, not only the ones being scored: check each row against identities in the
  table itself (speed x torque = mechanical power; efficiency = output / input power). Study 7's Table B-1 scored
  columns were right on all 428 rows, but the stator temperature was empty in every row and the phase voltage and
  current shifted in 345 (three rows lacked one value); nobody noticed for a day because nothing used them, until the
  temperature was the next thing needed.
- After the blind comparison, more test material may be opened to diagnose and document (user, 2026-11-23: "we can
  open up as much of the ORNL data as we want ... we just need to make sure we don't USE anything we wouldn't be
  provided with a real job"). Opening and using are different: a model input, a calibration or a choice between
  hypotheses may rest only on what a client would provide (specs, datasheets, routine tests such as back-EMF,
  resistance, inductance, no-load losses, and the operating conditions recorded with a test). Teardown-only data
  (study 7: the measured air-gap flux map) may be looked at and reported, never fed back into the model. When the
  line is unclear, ask, and log the decision either way.
- Even when data is allowed, locate it with a masked search, write the method and predictions, then open it once.
  Study 7 revision 2 predicted that ORNL's no-load spin loss would exceed the model's open-circuit iron loss 1.3-2.5
  times and close a 4.5-point efficiency gap; it matched the model (0.87-1.35) and moved the gap by 0.02 points. The
  miss was the finding: the gap is load-dependent.
- Isolate each effect and test it locally before carrying the model further (user, 2026-11-23: "otherwise
  calibration moves error elsewhere and hides it"): one change per revision, scored on its own against its own
  reference or measurement, with every geometry difference and assumption tracked in the case. Calibration is
  sometimes acceptable but is the risky option: when used, state what it could be hiding and re-test the quantities
  it was not fitted to.
- A calibrated value far outside its own measurement is a model-form alarm, not a material finding. Study 7's
  back-EMF fit needed the remanence at 1.036 T against the 1.243 T measured on a sample (-17 %, about four times any
  plausible material scatter). Both hypotheses on the table were knobs (remanence, turns); none was "the model is
  not the drawing". It was: the magnet filled its pocket. Modelled as drawn, with the material as measured and
  nothing fitted, the back-EMF came within 4.6-11 % (revision 4), from +23.5 % blind. Order: geometry and template
  fidelity first (build-model step 3), then material and conditions, calibration last; and when a fit is needed,
  list model-form causes as hypotheses beside the parameter ones.
- A calibration makes the fitted quantity right by construction and says nothing about the others. A wrong knob
  can match the back-EMF exactly and still misplace inductance, saturation, leakage and torque per ampere, because
  it changes the material where the model's error was in the circuit. Prefer the explanation that reproduces the
  measurement without fitting, then check it on quantities it was not tuned to.
- Match the test's operating conditions with what the test recorded before blaming the model: study 7 assumed one
  winding temperature (100 C); ORNL logged 43-207 C per point, and using it closed 0.45 points of the gap and a
  quarter of the missing loss at high torque (revision 3).
- Before using, dismissing or explaining away a number from a source, read the source's own definition of it: its
  abbreviation, glossary or parameter list, and the condition (temperature, load, units) it is stated at. Separate a
  source's measurements and hardware facts from its own design-study model inputs; the latter are neither data nor
  errors. Study 7 read ORNL's design-report "magnet strength" of 1.12 T as a value lowered to compensate a filled pocket;
  the report labels it BrT and defines Br as the remanence at 20 C, and 1.243 T at -0.1 %/C is 1.12 T at about
  119 C: most likely a hot value (corrected the same day, CALIBRATION_PLAN.md). Do not infer intent from a sketch.
- Assemble the client data pack BEFORE the first model revision, not one item per revision: drawings, bill of
  materials with masses, material data, routine tests, and the reports that benchmark the same hardware later.
  Cross-check every dimension that drives a revision against an independent quantity (mass, volume, density). Study
  7 revision 4 rested on a 5.31 mm magnet from a design-study table; a later benchmark report (ORNL/TM-2010/253
  Table 2.7) gives 6.5 mm, 10.2 cm3 and 77 g, and 77 g at 5.31 mm would need 9.1 g/cm3, impossible for NdFeB. One
  search for "2004 Prius magnet mass" would have prevented a revision built on a wrong input (user, 2026-11-23:
  "stop guessing values ... stop being afraid to view things that we would usually have").
- When a report's text leaves out a fact (a material, a part, a length), look at its photographs and drawings
  before calling it unknown. A part photographed next to a known material in the same light is evidence; record it
  as "from the photo", carry the other case as a band, and still put it to the client. Study 7's rotor end clamping
  piece: no material in any text; TM-2004/137 Fig. 9 shows a copper-coloured disc beside grey laminations (non-
  magnetic, so end leakage of 1-2 %, not the large short a steel plate would give), and the same photo gives the
  rotor stack, 3.290 in, against the model's 83.82 mm.
