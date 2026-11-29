"""Study 4 part 2: the bracket arm's first natural frequency with a real bolted root, against part 1's ideal clamp.

Model:     ccx_bracket_bolted (models/fea/bracket_bolted.py): the bar bolted flat on a pad under a clamp plate, two
           preloaded 1/4-20 bolts, half model. Four solves per point: part 1's ideal clamp on the same mesh, the joint
           bonded (upper bound), and the joint in preloaded frictional contact twice: sticking (no point slips: the
           interface when the vibration reverses) and slipping (mu as given, CalculiX's slip tangent where the
           preload left points at the friction limit: the lower bound, on which the requirement is judged).
Metrics:   first natural frequency of each (Hz), the drop from the ideal clamp, the overhang's mass, the clamp force.
Reference: Timoshenko beam (validation/beam_vibration.py), clamped and on the root's 2 x 2 flexibility measured on
           the 3D model (the joint's tip flexibility under a tip force and a tip couple, perturbation steps about the
           preloaded state, less the ideal clamp's, mapped to the clamp line): the 3D frequency's drop from the ideal
           clamp against the beam's drop (independent of the 3D plate effect at the root, +0.9 % in part 1), for the
           bonded and the stick joints (symmetric); Maxwell's reciprocity of the tip flexibility (exact for the ideal
           clamp); the order ideal >= bonded >= stick >= slip; the clamp force against the target preload.
Run-level: GCI over mesh_scale for each section (scenarios sharing thickness, width, friction and a fixed penalty
stiffness, if one is set).
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from harness.backend_base import Backend, failed
from harness.checks import check
from harness.convergence import describe, discretization_uncertainty
from harness.study import Study
from validation import beam_vibration as bv

WRITER = "models/fea/bracket_bolted.py"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_W = _load(Path(__file__).resolve().parent.parent / WRITER, "bracket_bolted_repo")
PARAMS = _W.PARAMS
VARIANTS = ("ideal", "bonded", "stick", "slip")


def beam_frequency(p: dict, springs: tuple[float, float] | None) -> float:
    L, b, h = (float(p[k]) for k in ("free_length_mm", "width_mm", "thickness_mm"))
    E, nu, rho = (float(p[k]) for k in ("youngs_modulus_MPa", "poisson_ratio", "density_t_per_mm3"))
    f, _, _ = bv.timoshenko_modes(L, E, nu, b * h ** 3 / 12, b * h, rho, n_modes=1, n_el=400, root_springs=springs)
    return float(f[0])


class CalculiXBracketBolted(Backend):
    sources = (WRITER,)

    def __init__(self):
        from studies.cantilever import find_freecadcmd

        self.ccx = find_freecadcmd().parent / "ccx.exe"
        self._versions: dict = {}

    def prepare(self, source_dir=None, log_dir=None):
        self.W = _load(self.source_path(WRITER, source_dir), "bracket_bolted_saved")
        c = subprocess.run([str(self.ccx), "-v"], capture_output=True, text=True, timeout=60)
        self._versions = {"CalculiX": (c.stdout.strip().splitlines() or ["?"])[-1]}

    def _run(self, work: Path, name: str, timeout: float):
        r = subprocess.run([str(self.ccx), "-i", name], cwd=work, capture_output=True, text=True, timeout=timeout)
        (work / f"{name}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
        if r.returncode != 0 or not (work / f"{name}.dat").exists():
            raise RuntimeError(f"CalculiX {name} failed (exit {r.returncode})")
        return self.W.read_blocks(work / f"{name}.dat"), self.W.read_frequencies(work / f"{name}.dat")

    def _tip_flexibility(self, p, info, blocks) -> np.ndarray:
        """The tip's 2 x 2 flexibility on (w, theta) under the tip force F and the tip couple F L (the last two
        printed steps; perturbation steps print increments, the ideal model's static steps are linear): columns
        u_F / F and u_M / (F L). Work-conjugate to the loads, so Maxwell's reciprocity holds for a symmetric model."""
        tips = self.W.displacements(blocks, "TIP")
        F, L = float(p["tip_load_N"]), float(p["free_length_mm"])
        uF = np.array(self.W.root_compliance(info["tip_xyz"], tips[-2]))
        uM = np.array(self.W.root_compliance(info["tip_xyz"], tips[-1]))
        return np.column_stack([uF / F, uM / (F * L)])

    def _springs(self, p, info, blocks, C_ideal: np.ndarray):
        """The root's flexibility added by the joint, at the clamp line: C_root = T^-1 (C_tip - C_tip,ideal) T^-T with
        T = [[1, L], [0, 1]] (a root deflection w0 and rotation theta0 move the tip by w0 + theta0 L and theta0; the
        tip loads (F, M) load the root with (F, F L + M)). The beam takes the inverse of its symmetric part."""
        L = float(p["free_length_mm"])
        C = self._tip_flexibility(p, info, blocks)
        T = np.array([[1.0, L], [0.0, 1.0]])
        Ti = np.linalg.inv(T)
        Cr = Ti @ (C - C_ideal) @ Ti.T
        # symmetric root for the beam: the coupling from the couple's column (a root moment with no root shear: Cr[0, 1]
        # depends on the couple case alone). The force case's coupling Cr[1, 0] is not used: the contact tangent is
        # slightly unsymmetric (the stick joint's tip reciprocity 0.5 %, smoke run), and the root is only about 5 % of
        # the tip's flexibility, so that 0.5 % lands whole on Cr[1, 0] (3.9e-7 against 1.1e-8; then not positive)
        Crs = np.array([[Cr[0, 0], Cr[0, 1]], [Cr[0, 1], Cr[1, 1]]])
        return {"tip_flexibility": C.tolist(), "reciprocity": float(C[0, 1] / C[1, 0] - 1),
                "root_flexibility": Cr.tolist(), "root_stiffness": np.linalg.inv(Crs).tolist(),
                "k_w_N_per_mm": float(1 / Crs[0, 0]), "k_theta_Nmm_per_rad": float(1 / Crs[1, 1]),
                "tip_w_mm": float(C[0, 0] * float(p["tip_load_N"]))}

    def _clamp_force(self, p, info, blocks, applied):
        u = self.W.displacements(blocks, "BOLTN")[0]
        ids = info["bolt_nodes"]
        forces = []
        for b in range(2):
            h, r = u[ids[2 * b]], u[ids[2 * b + 1]]
            shortening = r[2] - h[2]
            forces.append(applied - info["k_bolt"] * shortening)   # full bolt: applied pair less the bolt's share
        return forces

    def solve(self, params, numerics, tolerance_scale=1.0):
        W = self.W
        work = Path(tempfile.mkdtemp(prefix="bracket_bolted_"))
        tmo = float(numerics.get("solver_timeout_s", 14400))
        keep = tuple(f"{v}.{e}" for v in ("ideal", "bonded", "slip", "stick") for e in ("inp", "dat", "log", "sta", "cvg"))

        def files():
            return {n: work / n for n in keep if (work / n).exists() and (work / n).stat().st_size < 60e6}

        out = {}
        try:
            info_i = W.write_deck(params, "ideal", work / "ideal.inp")
            bl_i, f_i = self._run(work, "ideal", tmo)
            C_ideal = self._tip_flexibility(params, info_i, bl_i)
            out["ideal"] = {"frequencies_Hz": f_i, "nodes": info_i["nodes"], "tip_flexibility": C_ideal.tolist(),
                            "reciprocity": float(C_ideal[0, 1] / C_ideal[1, 0] - 1),
                            "tip_w_mm": float(C_ideal[0, 0] * float(params["tip_load_N"]))}
            target = float(params["preload_N"])
            info_b = W.write_deck(params, "bonded", work / "bonded.inp", applied_preload_N=target)
            bl_b, f_b = self._run(work, "bonded", tmo)
            cf_b = self._clamp_force(params, info_b, bl_b, target)
            share = float(np.mean(cf_b)) / target
            out["bonded"] = {"frequencies_Hz": f_b, "nodes": info_b["nodes"], "clamp_force_N": cf_b,
                             "clamp_share": share, **self._springs(params, info_b, bl_b, C_ideal)}
            applied = target / share
            for name, mu in (("stick", float(params["stick_friction_coefficient"])),
                             ("slip", float(params["friction_coefficient"]))):
                info_c = W.write_deck(params, "contact", work / f"{name}.inp", applied_preload_N=applied, friction=mu)
                bl_c, f_c = self._run(work, name, tmo)
                if not f_c:
                    raise RuntimeError(f"{name}: no frequencies (the preload steps did not finish)")
                out[name] = {"frequencies_Hz": f_c, "nodes": info_c["nodes"], "friction": mu,
                             "applied_preload_N": applied,
                             "clamp_force_N": self._clamp_force(params, info_c, bl_c, applied),
                             "penalty_N_per_mm3": info_c["penalty_N_per_mm3"], "contact": W.contact_state(bl_c, mu),
                             **self._springs(params, info_c, bl_c, C_ideal)}
        except Exception as e:  # noqa: BLE001
            return failed(f"{type(e).__name__}: {e}") | {"files": files(), "cleanup": work, "outputs": out}
        for v in VARIANTS[1:]:
            s = out[v]
            try:
                s["beam_springs_Hz"] = beam_frequency(params, s["root_stiffness"])
            except (ValueError, np.linalg.LinAlgError) as e:     # a non-reciprocal root (slip) need not be positive
                s["beam_springs_Hz"], s["beam_error"] = float("nan"), str(e)
        out["beam_clamped_Hz"] = beam_frequency(params, None)
        f1 = np.array([out[v]["frequencies_Hz"][0] for v in VARIANTS])
        series = {"variant": np.arange(len(VARIANTS), dtype=float), "first_frequency_Hz": f1}
        return {"success": True, "message": f"{' / '.join(VARIANTS)} f1 {f1.round(2).tolist()} Hz "
                f"({out['slip']['nodes']} nodes)", "nfev": None, "series": series, "outputs": out,
                "files": files(), "cleanup": work}

    def tool_versions(self):
        return self._versions


class BracketBoltedStudy(Study):
    name = "bracket_bolted"
    models = {"ccx_bracket_bolted": CalculiXBracketBolted}
    metrics = frozenset({"first_frequency_Hz", "first_frequency_stick_Hz", "first_frequency_bonded_Hz",
                         "first_frequency_ideal_Hz", "frequency_drop_rel", "overhang_mass_g", "clamp_force_N"})
    param_names = PARAMS
    series_file = "first_frequency.csv"
    compare_description = "max relative difference of the first frequency (ideal, bonded, stick, slip)"

    def derive(self, params):
        L, b, h, rho = (float(params[k]) for k in ("free_length_mm", "width_mm", "thickness_mm", "density_t_per_mm3"))
        return {"overhang_mass_g": L * b * h * rho * 1e6, "beam_clamped_Hz": beam_frequency(params, None)}

    def compute_metrics(self, series, params, case, outputs=None):
        f = {v: outputs[v]["frequencies_Hz"][0] for v in VARIANTS}
        L, b, h, rho = (float(params[k]) for k in ("free_length_mm", "width_mm", "thickness_mm", "density_t_per_mm3"))
        # the requirement is judged on the slip linearisation: the lower bound of the bracket stick-slip
        return {"first_frequency_Hz": f["slip"], "first_frequency_stick_Hz": f["stick"],
                "first_frequency_bonded_Hz": f["bonded"], "first_frequency_ideal_Hz": f["ideal"],
                "frequency_drop_rel": 1 - f["slip"] / f["ideal"], "overhang_mass_g": L * b * h * rho * 1e6,
                "clamp_force_N": float(np.mean(outputs["slip"]["clamp_force_N"]))}

    def verify_point(self, case, point, pdir, series, backend):
        tol = case["verification"]
        p, out, m = point["parameters"], point["solver_outputs"], point["metrics"]
        fb = out["beam_clamped_Hz"]
        target = float(p["preload_N"])
        fi, fbo = m["first_frequency_ideal_Hz"], m["first_frequency_bonded_Hz"]
        fst, fsl = m["first_frequency_stick_Hz"], m["first_frequency_Hz"]
        st, sl = out["stick"], out["slip"]

        def spring_beam(f3d, s):
            return abs((f3d / fi) / (s["beam_springs_Hz"] / fb) - 1)

        checks = [
            check("ideal_against_beam", "|3D ideal clamp / Timoshenko clamped - 1 - plate effect| (part 1: the 3D "
                  f"clamped arm {100 * float(tol['plate_effect_rel']):.1f} % stiffer than the beam)",
                  abs(fi / fb - 1 - float(tol["plate_effect_rel"])), tol["ideal_beam_rel_tol"]),
            check("order", "ideal >= bonded >= stick >= slip first frequency (0 = yes)",
                  0.0 if fi >= fbo >= fst >= fsl else 1.0, 0.0, kind="validity"),
            check("preload", "|clamp force per bolt / target - 1|, stick and slip solves",
                  max(abs(f / target - 1) for f in st["clamp_force_N"] + sl["clamp_force_N"]), tol["preload_rel_tol"]),
            check("spring_beam_stick", "|3D drop from the ideal clamp (stick / ideal) / beam drop on the root's 2 x 2 "
                  "flexibility (the stick joint's tip flexibility less the ideal clamp's, at the clamp line) - 1|",
                  spring_beam(fst, st), tol["spring_beam_rel_tol"]),
            check("spring_beam_bonded", "the same for the bonded joint", spring_beam(fbo, out["bonded"]),
                  tol["spring_beam_rel_tol"]),
            check("reciprocity_ideal", "|C_w,M / C_theta,F - 1| of the ideal clamp's tip flexibility (Maxwell, exact "
                  "for the linear model: checks the tip measurement)", abs(out["ideal"]["reciprocity"]),
                  tol["reciprocity_tol"]),
            check("reciprocity_stick", "the same for the stick joint (a symmetric tangent gives 0; the slip "
                  "tangent is unsymmetric, its value is reported)", abs(st["reciprocity"]), tol["reciprocity_tol"]),
            check("no_slip_in_stick", "share of the closed contact points at the friction limit in the stick solve",
                  st["contact"].get("slip_fraction", 1.0), tol["stick_slip_share_max"], kind="validity"),
            check("contact_closed", "share of the contact points open at the end of the preload (slip solve)",
                  1 - sl["contact"]["closed"] / max(1, sl["contact"]["points"]), tol["open_share_max"],
                  kind="validity"),
        ]
        bracket_figure(pdir / "response.png", out, p, m)
        return checks

    def verify_run_level(self, case, manifest, points):
        tol = case["verification"]
        done = [pt for pt in manifest["points"] if pt["status"] == "completed"]
        groups: dict[tuple, list] = {}
        for pt in done:
            pp = pt["parameters"]
            # a fixed penalty (penalty_N_per_mm3 > 0) is part of the model: points with different ones are not mesh
            # levels of one study (0: the penalty follows the mesh, as bracket_bolted's first run)
            key = (round(float(pp["thickness_mm"]), 6), round(float(pp["width_mm"]), 6),
                   round(float(pp["friction_coefficient"]), 6), round(float(pp.get("penalty_N_per_mm3", 0) or 0), 3))
            groups.setdefault(key, []).append(pt)
        checks, detail = [], {}
        for (t, w, mu, K), pts in sorted(groups.items()):
            pts = sorted(pts, key=lambda pt: -float(pt["parameters"]["mesh_scale"]))
            tag = f"t{t:g}_w{w:g}_mu{mu:g}" + (f"_K{K:g}" if K else "")
            if len(pts) == 1:                      # a single sensitivity point (friction): reported, no mesh study
                continue
            if len(pts) < 3:
                checks.append(check(f"mesh_convergence_{tag}", "needs >= 3 mesh levels", float("inf"), 0.0))
                continue
            fine = pts[:3]
            hs = tuple(1.0 / float(pt["parameters"]["mesh_scale"]) for pt in fine)
            for metric in ("first_frequency_Hz", "first_frequency_stick_Hz", "first_frequency_bonded_Hz"):
                u = discretization_uncertainty(hs, tuple(pt["metrics"][metric] for pt in fine), design_order=2,
                                               noise_floor=tol["mesh_noise_rel"])
                detail[f"{tag}_{metric}"] = u
                checks.append(check(f"discretization_{tag}_{metric}", f"relative discretization uncertainty of "
                                    f"{metric} ({tag}), {describe(u)}", u["uncertainty"], tol["gci_max"]) |
                              {"metric": metric})
        return checks, detail


def bracket_figure(path, out, p, m):
    from harness.plotting import SERIES_1, SERIES_2, SURFACE, TEXT, TEXT_2, _style, plt

    fig, ax = plt.subplots(figsize=(7, 3.6))
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    names = ["ideal clamp\n(part 1)", "bolted,\nbonded", "bolted,\nsticks", "bolted,\nslips"]
    vals = [m["first_frequency_ideal_Hz"], m["first_frequency_bonded_Hz"], m["first_frequency_stick_Hz"],
            m["first_frequency_Hz"]]
    ax.bar(names, vals, color=[TEXT_2, SERIES_2, SERIES_2, SERIES_1], width=0.55)
    for i, v in enumerate(vals):
        ax.text(i, v + 1, f"{v:.1f} Hz", ha="center", va="bottom", fontsize=9, color=TEXT)
    ax.axhline(250.0, color=TEXT, ls=":", lw=1.0)
    ax.text(-0.45, 250.5, "250 Hz minimum", ha="left", va="bottom", fontsize=8, color=TEXT)
    ax.set_ylim(min(vals + [250]) * 0.9, max(vals) * 1.05)
    ax.set_ylabel("first natural frequency (Hz)")
    fig.suptitle(f"{float(p['thickness_mm']):.3g} x {float(p['width_mm']):.3g} mm arm, mesh x{float(p['mesh_scale']):g}",
                 fontsize=10, color=TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


STUDY = BracketBoltedStudy()
