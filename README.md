# phong-thuy-corpus

**An open, citable, machine-checkable corpus of Vietnamese phong thủy
(dương trạch feng shui) and building-regulation rules for floor plans** —
with a reference checker, four annotated reference plans, and an
inter-school conflict benchmark.

> **Corpus mở, trích dẫn được, kiểm tra được bằng máy** gồm các luật phong
> thủy dương trạch và quy chuẩn xây dựng Việt Nam trên đồ thị mặt bằng —
> kèm engine kiểm tra tham chiếu và benchmark đo mức vênh giữa trường phái.

## Why this exists

Prior computational feng shui work (Form Follows Feng-shui, JAABE 2005;
Siheyuan algorithmic-design tools, 2020; parametric Lý Khí studies, 2025)
buried its rules inside prototypes and Grasshopper scripts that died with
the paper. Nobody had published the rules **as data**: versioned, cited,
school-attributed, executable, tested. This repository is that artifact —
the same knowledge-as-data approach used for legal-norm formalization
(LN2FR/JURIX), applied to a normative tradition that constrains how tens of
millions of Vietnamese homes are designed.

Four claims, each carried by a concrete piece of the repo:

1. **The corpus is the contribution** — every rule in
   [`corpus/`](corpus/) is a YAML record: predicate over a plan graph +
   classical/regulatory source + school + severity + test cases.
2. **School is a first-class parameter** — Bát Trạch and Huyền Không
   disagree *structurally*; [`docs/BENCHMARK.md`](docs/BENCHMARK.md)
   measures a **39.6% direct conflict rate** (vận 9, 192 configurations)
   instead of silently picking a school. Formalizing a knowledge tradition
   ≠ validating it.
3. **Regulation sits beside tradition** — QCVN 04:2021/BXD and
   TCVN 9411:2012 rules run in the same engine on the same plan, because a
   generative floor-plan system for Vietnam must satisfy function +
   phong thủy + quy chuẩn simultaneously.
4. **Fixtures, not rooms** — feng shui operates on stoves, beds, altars
   and door axes; public floor-plan datasets only annotate rooms. The
   [plan schema](docs/SCHEMA.md) is the missing annotation layer.

## Quick start

```bash
make install && make test        # 147 tests
make demo                        # check the good & bad tube-house plans
PYTHONPATH=src .venv/bin/python -m phongthuy menh 1988 nam
PYTHONPATH=src .venv/bin/python -m phongthuy chart --van 9 --facing 180
PYTHONPATH=src .venv/bin/python -m phongthuy check examples/can_ho_van8.json
```

A check report scores each school separately:

| Plan | Bát Trạch | Hình thế | Huyền Không | Quy chuẩn |
|---|---|---|---|---|
| `nha_ong_thuan` (4×20 m, chủ 1988 nam, hướng Nam) | 100 | 100 | 85.4 | 100 |
| `nha_ong_nghich` (4×20 m, chủ 1985 nam, hướng Nam) | 0 | 15.2 | 85.4 | 0 |
| `can_ho_bac` (72 m², chủ 1990 nữ, hướng Tý, vận 9) | 0 | 100 | 92.7 | 100 |
| `can_ho_van8` (24 m² studio, Thìn/Tuất vận 8) | n/a (no owner) | 100 | 14.6 | 0 |

Two plans carry the point. `nha_ong_thuan` is perfect under three rule
systems yet misses vượng tinh đáo hướng under Huyền Không. `can_ho_bac` is
sharper still: Huyền Không scores it 92.7 (facing star 9 at the facing
palace, the best vận-9 pattern) while Bát Trạch scores the *same plan* 0
for its 1990 female owner — the inter-school conflict at plan level, made
visible by running both.

## What's inside

```
corpus/            35 rules as YAML data (CC BY 4.0)
  bat_trach/        8 rules — du niên giữa cung mệnh và môn/táo/sàng/bàn thờ
  hinh_the/        13 rules — trục khí, trung cung, kiêng kỵ bàn thờ (đặc thù VN)
  huyen_khong/      6 rules — tinh bàn vận-sơn-hướng, ngũ hoàng, thượng sơn hạ thủy
  quy_chuan/        8 rules — QCVN 04:2021/BXD, TCVN 9411:2012
schema/            JSON Schema for the plan graph
src/phongthuy/     reference engine: mệnh, du niên, phi tinh, geometry, checker, CLI
examples/          4 reference plans (the corpus test fixtures)
docs/              SCHEMA.md, METHODOLOGY.md, BENCHMARK.md (generated)
scripts/           conflict benchmark generator
```

Every rule looks like this:

```yaml
- id: BT-002
  ten: "Bếp tọa cung hung (tọa hung)"
  school: bat_trach
  severity: major
  predicate: {fn: bt_fixture_toa, args: {fixture_type: bep_nau, want: hung}}
  sources:
    - {type: classical, ref: "Dương Trạch Tam Yếu", locator: "luận táo"}
  tests:
    - {fixture: nha_ong_thuan, expect: pass}
    - {fixture: nha_ong_nghich, expect: fail}
```

Source provenance is graded (`classical` / `folk` / `regulation` /
`standard`), and rules whose classical pedigree is unverified are marked
`status: needs_review` — provenance grading is a feature of the corpus,
not an apology.

## Verified engine behavior

- Cung mệnh formula cross-checked against published lookup tables
  (including the quái-5 substitutions and post-2000 years).
- Flying-star charts reproduce published cách cục: vận 8 Tý/Ngọ song tinh
  đáo hướng, vận 8 Thìn/Tuất thượng sơn hạ thủy, and the vận-9 property
  that all 24 mountains yield song tinh đáo hướng or đáo tọa.
- Every corpus rule's test cases run in CI against the reference plans.

## Limitations (v0.1)

- Sector assignment uses one of several professional conventions
  (bbox center + 45° wedges + central ninth); see
  [METHODOLOGY.md](docs/METHODOLOGY.md).
- No kiêm hướng (thế quái) handling; facings within ~3° of mountain
  boundaries are out of scope.
- Birth years are treated as lunar years; born-before-Lập-xuân adjustment
  is the annotator's responsibility (the engine warns).
- Regulation locators pinned to document level; article-level pins pending
  primary-source verification (flagged per rule via `locator_note`).
- Rectangular rooms only.

## Roadmap

Fixture-annotation layer for RPLAN → FengShuiBench score distributions →
expert inter-annotator agreement study (3–5 thầy phong thủy × 30 plans) →
ASP/clingo backend to flip the checker into a generator. Details in
[METHODOLOGY.md](docs/METHODOLOGY.md).

## License & citation

Code MIT; corpus additionally CC BY 4.0. Cite via [CITATION.cff](CITATION.cff).

*This is a formalization of a normative tradition for research and design
tooling — not metaphysical advice, and not a substitute for professional
consultation (về cả phong thủy lẫn pháp lý xây dựng).*
