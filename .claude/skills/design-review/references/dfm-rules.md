# DFM rules by process

From CMU BaratiLab's dfm-review skill (MIT). These are typical guidelines with no stated source: good for spotting
problems, not for a verdict. Confirm any value a finding rests on with the supplier or the process handbook, and
say which.

## CNC milling and turning
| Rule | Guideline |
|---|---|
| Internal corner radius | at least 1/3 of the cavity depth and at least R1; a little over the tool radius (R3.2 for a 6 mm tool) |
| Pocket depth | up to 4x tool diameter economical, 6x possible |
| Wall thickness | aluminium 0.8 mm, steel 0.5 mm, plastic 1.5 mm minimum |
| Hole depth | up to 4x diameter with a standard drill, 10x with peck drilling; standard drill sizes |
| Thread depth | 1.5x diameter is enough; avoid more than 3x |
| Tolerances | +/-0.1 standard, +/-0.025 achievable, under +/-0.01 grinding and costly |
| Surface finish | Ra 3.2 as machined; Ra 1.6 one extra pass; Ra 0.8 or better costly |
| Setups | as few as possible: features reachable from one or two directions |
| Text | engraved, not embossed, 0.5 mm stroke or more |
| Sharp external edges | specify an edge break |

## Sheet metal
| Rule | Guideline |
|---|---|
| Inside bend radius | at least the thickness t |
| Flange length | at least 4t (3t + R) |
| Hole to bend | at least 2.5t + R |
| Hole to edge | at least 2t; hole diameter at least t |
| Bend relief | width at least t, depth at least R + t |
| Slot width | at least 1.5t |
| Tolerance | +/-0.1 punched, +/-0.25 across bends |
| Thickness | one gauge per part |

## Injection moulding
| Rule | Guideline |
|---|---|
| Wall | uniform; ABS and PC 1.2-3.5 mm, PP 0.8-3.8, PA 0.8-3.0; steps under 15 %, tapered 3:1 |
| Draft | at least 0.5 deg (1-2 typical); add 1 deg per 0.025 mm of texture depth |
| Ribs | 0.5-0.6x the wall thick, up to 3x the wall high, spaced at least 2x the wall |
| Bosses | OD about 2x the screw diameter, wall 0.6x nominal, cored and gusseted |
| Corners | inside R at least 0.5x the wall; outside R = inside R + wall |
| Undercuts | avoid, or use bump-offs, pass-through cores or side actions (cost) |
| Blind holes | depth up to 3x diameter |
| Gates and weld lines | away from load-bearing and cosmetic faces |

## Casting
Die casting walls at least 1.5 mm, sand casting 3-5 mm; draft 1-3 deg; uniform sections; fillets everywhere;
1-3 mm machining allowance on machined faces.

## Additive manufacturing
| Process | Min wall (mm) | Min hole (mm) | Overhang | Notes |
|---|---|---|---|---|
| FDM | 1.2 | 2 | up to 45 deg unsupported | weak across layers: put the load in the build plane |
| SLA | 0.6 | 0.5 | supports needed | drain holes of 3.5 mm or more in hollow parts |
| SLS / MJF | 0.8 | 1.5 | no supports | powder escape holes |
| Metal LPBF | 0.4 | 1.0 | up to 45 deg, supports machined off | stress relief; HIP for fatigue |

## Process by volume and geometry
| Annual volume | Prismatic metal | Thin-wall plastic | Sheet-like | Complex internal |
|---|---|---|---|---|
| 1-50 | CNC | CNC, SLA, MJF | laser cut and brake | additive |
| 50-1,000 | CNC | urethane casting, MJF | laser and brake | additive or investment casting |
| 1k-10k | CNC or die casting | aluminium-tool moulding | turret and brake, progressive die | investment casting |
| over 10k | die casting and finish machining | steel-tool moulding | progressive die, stamping | die casting with cores |

At low volume machining beats moulding even for awkward geometry; tooling is the cost that volume pays off.
