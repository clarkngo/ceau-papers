"""Paper 2 delivery plans A/B/C one-pager (two sides) -> Word.

Usage: python3 -I build_plans.py OUT.docx
Diagrams are drawn with matplotlib into paper2/figs/.
"""
import sys, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, 'figs'); os.makedirs(FIGS, exist_ok=True)

NAVY = '#1F3A5F'; INK = '#24303D'; MUTED = '#5B6673'
C_BASE = '#8A95A3'; C_DELIV = '#2F6DB5'; C_IMM = '#E08A1E'; C_DEL = '#2E8B57'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'text.color': INK,
                     'axes.edgecolor': '#B8C0CA', 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': INK})

# ---------------- Figure 1: three timelines ----------------
def fig_timelines(path):
    fig, ax = plt.subplots(figsize=(7.4, 2.3), dpi=220)
    plans = [
        ('Plan A\nMicro-course', [(0, 0.15, C_BASE, 'T0'), (0.2, 1.0, C_DELIV, '4 modules (~3 h)'),
                                  (1.05, 0.2, C_IMM, 'T1'), (3.0, 0.25, C_DEL, 'T2')]),
        ('Plan B\n1-day workshop', [(0, 0.15, C_BASE, 'T0'), (0.2, 0.18, C_DELIV, ''),
                                    (0.4, 0.15, C_IMM, 'T1'), (2.2, 0.25, C_DEL, 'T2')]),
        ('Plan C\n3 weeks async', [(0, 0.15, C_BASE, 'T0'), (0.2, 3.0, C_DELIV, 'Weekly module + CEAU task + feedback'),
                                   (3.25, 0.2, C_IMM, 'T1'), (5.2, 0.25, C_DEL, 'T2')]),
    ]
    for i, (name, segs) in enumerate(plans):
        y = 2 - i
        ax.plot([0, 5.6], [y, y], color='#E3E7EC', lw=1, zorder=0)
        for x, w, c, lab in segs:
            ax.add_patch(FancyBboxPatch((x, y - 0.22), w, 0.44, boxstyle='round,pad=0,rounding_size=0.06',
                                        fc=c, ec='none', zorder=2))
            if lab:
                inside = w > 0.6
                ax.text(x + w / 2 if inside else x + w / 2, y if inside else y + 0.36, lab, ha='center', va='center',
                        fontsize=7.6 if inside else 7.8, color='white' if inside else INK, zorder=3,
                        fontweight='bold' if not inside else 'normal')
        if i == 1:
            ax.text(0.29, y - 0.38, '6–7 h in person', ha='left', va='center', fontsize=7.4, color=C_DELIV)
        # delay bracket
        end_imm = [s for s in segs if s[3] == 'T1'][0]; t2 = [s for s in segs if s[3] == 'T2'][0]
        x0 = end_imm[0] + end_imm[1]; x1 = t2[0]
        ax.annotate('', xy=(x1 - 0.03, y - 0.05), xytext=(x0 + 0.03, y - 0.05),
                    arrowprops=dict(arrowstyle='<->', color=MUTED, lw=0.8))
        ax.text((x0 + x1) / 2, y + 0.12, '2 weeks, no teaching', ha='center', fontsize=7, color=MUTED)
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels([p[0] for p in plans], fontsize=8.6, fontweight='bold')
    ax.set_xticks(range(0, 6)); ax.set_xticklabels([f'Week {k}' for k in range(0, 6)], fontsize=7.8)
    ax.set_xlim(-0.1, 5.65); ax.set_ylim(-0.6, 2.6)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.tick_params(axis='y', length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c) for c in (C_BASE, C_DELIV, C_IMM, C_DEL)]
    ax.legend(handles, ['T0 baseline (no AI)', 'Instruction with AI tutor (CEAU tasks)', 'T1 immediate check (no AI)',
                        'T2 delayed transfer (no AI, new product)'], ncol=4, fontsize=7, frameon=False,
              loc='upper center', bbox_to_anchor=(0.45, 1.2), handlelength=1.2, columnspacing=1.1)
    fig.tight_layout(); fig.savefig(path, bbox_inches='tight'); plt.close(fig)

# ---------------- Figure 2: design inside every plan ----------------
def fig_design(path):
    fig, ax = plt.subplots(figsize=(7.4, 2.15), dpi=220); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 3.2)
    def box(x, y, w, h, title, body, fc, ec):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec=ec, lw=1))
        ax.text(x + w / 2, y + h - 0.2, title, ha='center', va='top', fontsize=8.2, fontweight='bold', color=NAVY)
        ax.text(x + w / 2, y + h - 0.52, body, ha='center', va='top', fontsize=7.1, color=INK, linespacing=1.3)
    def arrow(x0, y0, x1, y1):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=10, color=MUTED, lw=1))
    box(0.05, 0.55, 1.75, 2.1, 'Learners', 'Recruited with\npartner community\n\nRandomized\n(individual or\ncohort) to\none of 3 arms', '#F3F5F8', '#C9D1DB')
    arms = [('Arm G  Generic', 'Standard module, English'), ('Arm L  Language-localized', 'Same module, translated'),
            ('Arm X  Contextualized', 'Language + local cultural /\noccupational examples')]
    for k, (t, b) in enumerate(arms):
        y = 2.25 - k * 0.85
        ax.add_patch(FancyBboxPatch((2.25, y), 2.6, 0.68, boxstyle='round,pad=0.02,rounding_size=0.1',
                                    fc='#EAF1F8', ec='#9DB7D5', lw=1))
        ax.text(3.55, y + 0.49, t, ha='center', fontsize=7.9, fontweight='bold', color=NAVY)
        ax.text(3.55, y + 0.2, b, ha='center', fontsize=6.9, color=INK, va='center', linespacing=1.15)
        arrow(1.82, 1.6, 2.22, y + 0.34)
        arrow(4.88, y + 0.34, 5.3, 1.6)
    ax.text(3.55, 0.3, 'Held equal: objectives, AI tutor, time, human support, tests', ha='center', fontsize=6.8,
            color=MUTED, style='italic')
    box(5.32, 0.55, 2.05, 2.1, 'Evidence', 'Product score\nCEAU rubric (process)\nT1 secure no-AI task\nT2 delayed transfer\nLogs · access · survey\nObservation / interview', '#FFF6E8', '#E9C893')
    arrow(7.4, 1.6, 7.78, 1.6)
    box(7.8, 0.55, 2.15, 2.1, 'Questions', 'Do arms differ?\n(P2-RQ1, P4)\nWhy? (P2-RQ2)\nFor whom not?\n(P2-RQ3, P5)\nDoes CEAU add\nprediction? (P6, P7)', '#EAF6EC', '#9CCBA9')
    fig.tight_layout(); fig.savefig(path, bbox_inches='tight'); plt.close(fig)

f1 = os.path.join(FIGS, 'plans-timeline.png'); f2 = os.path.join(FIGS, 'design-core.png')
fig_timelines(f1); fig_design(f2)

# ---------------- Document ----------------
d = Document(); sec = d.sections[0]
sec.left_margin = sec.right_margin = Cm(1.6); sec.top_margin = Cm(1.3); sec.bottom_margin = Cm(1.2)
st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(9.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
st.paragraph_format.space_after = Pt(3); st.paragraph_format.line_spacing = 1.05
NAVYc = RGBColor(0x1F, 0x3A, 0x5F); MUTEDc = RGBColor(0x5B, 0x66, 0x73)

def shade(cell, fill):
    p = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), fill); p.append(s)

def rich(p, text, size=None):
    import re
    for part in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if not part: continue
        if part.startswith('**'): r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith('*'): r = p.add_run(part[1:-1]); r.italic = True
        else: r = p.add_run(part)
        if size: r.font.size = Pt(size)
    return p

def head(text, size=11.5, before=6):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = NAVYc
    p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(2); return p

def table(header, rows, widths, size=8.3, fills=None):
    t = d.add_table(rows=1, cols=len(header)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ''; rich(c.paragraphs[0], f'**{h}**', size); shade(c, (fills or {}).get(i, 'DCE6F1'))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''; rich(cells[i].paragraphs[0], v, size)
            cells[i].paragraphs[0].paragraph_format.space_after = Pt(0)
    for row in t.rows:
        for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    return t

# Title
p = d.add_paragraph(); r = p.add_run('Paper 2 · Three ways to run the study'); r.bold = True; r.font.size = Pt(17); r.font.color.rgb = NAVYc
p.paragraph_format.space_after = Pt(0)
p = d.add_paragraph(); rich(p, 'Plan A micro-course · Plan B one-day workshop · Plan C three weeks async, and how we would measure classroom effectiveness', 10)
for r in p.runs: r.font.color.rgb = MUTEDc
p = d.add_paragraph(); rich(p, 'Draft for discussion, Clark Ngo for Jim O’Farrell · 14 Dec 2026 · v1 · Builds on Charter V5 §4 and the manuscript’s five effectiveness dimensions; nothing here is agreed.', 8)
for r in p.runs: r.font.color.rgb = MUTEDc

head('The core is the same in every plan', before=4)
rich(d.add_paragraph(), 'Only the **delivery format** changes. Each plan teaches the same pricing module (the mango → tomato example) with the same AI tutor and CEAU tasks, compares the three charter conditions, and tests learners without AI at baseline, straight after, and two weeks later on a new product. *Naming note:* the charter calls the conditions A, B, C; here they are **Arms G, L, X** so they don’t clash with Plans A, B, C.')
d.add_picture(f2, width=Cm(16.4)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

head('How the three plans run over time')
d.add_picture(f1, width=Cm(16.4)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

table(['', 'Plan A · Micro-course', 'Plan B · 1-day workshop', 'Plan C · 3 weeks async'], [
    ['**Format**', 'Self-paced, phone-friendly; 4 modules of 30–45 min in one week. AI tutor built in; voice notes allowed.',
     'In person, one cohort per day; facilitator + AI tutor; CEAU tasks done in pairs, then alone; short oral check-out.',
     'One module a week for 3 weeks; a CEAU task each week with feedback and a revision; online discussion.'],
    ['**Randomize**', 'Individuals (link assigns the arm)', 'Whole cohorts (cluster); need ≥6 cohorts', 'Individuals or cohorts'],
    ['**Best tests**', 'P5 access & reach; scale; H4', 'P1–P3 observed; CEAU rater training; oral evidence (P5)', 'P7 temporality; repeated CEAU scores; H2'],
    ['**Main risk**', 'Thin human support; AI use outside the course; drop-off', 'One dose; few clusters; facilitator effect', 'Attrition; outside AI use; 3-week burden'],
    ['**Rough size**', '~50 per arm (150) for a medium effect*', '6–9 cohorts of 15–20', '~50 per arm (150)*'],
    ['**Cost / effort**', 'Low per learner; build effort up front', 'Highest per learner (room, facilitators, travel)', 'Medium; weekly feedback is the cost driver'],
], widths=[2.2, 5.1, 5.1, 5.2])
p = d.add_paragraph(); rich(p, '*Rough estimate for d ≈ 0.5 with baseline adjustment; needs a formal power analysis once outcomes are fixed. Cohort designs need more learners because of clustering.', 7.5)
for r in p.runs: r.font.color.rgb = MUTEDc

head('Suggested route (for discussion)')
rich(d.add_paragraph(style='List Bullet'), '**Pilot with Plan B** (2–3 cohorts): test usability, timing and the localization with the partner community, train raters, and check CEAU inter-rater agreement before anything is scored for the study.')
rich(d.add_paragraph(style='List Bullet'), '**Main study with Plan C**: it gives the most leverage on P7 and H2 (delayed retention and transfer), which the charter names as priorities, and repeated CEAU scores over 3 weeks.')
rich(d.add_paragraph(style='List Bullet'), '**Plan A as an access arm or later replication**: it is the cheapest way to test reach on low-bandwidth phones (P5, H4) once the module is stable.')

# ---------------- Page 2: measures ----------------
d.add_page_break()
p = d.add_paragraph(); r = p.add_run('Measuring classroom effectiveness'); r.bold = True; r.font.size = Pt(15); r.font.color.rgb = NAVYc
rich(d.add_paragraph(), 'The same measures run in all three plans, organized by the manuscript’s **five effectiveness dimensions** plus the direct test of CEAU (P6). “Classroom effectiveness” here means the learner can do it **later, alone, on something new**, not that the AI-assisted product looked good.')

table(['Dimension', 'What we measure', 'Instrument / when', 'What would count against us'], [
    ['**Verified learning** (H1, H2, P7)', 'Unaided pricing performance and explanation; retention; transfer to a new product',
     'Secure no-AI tasks at T0, T1, T2; blind-scored with an analytic rubric; T2 uses a new product (tomatoes)', 'Arms differ at T1 but not T2; AI-assisted products high, unaided scores flat'],
    ['**Retained learner agency** (P2, P3)', 'Who framed, calculated, checked and decided; justified accept/revise/reject of AI advice; help-seeking',
     'CEAU rubric on process evidence; tutor logs (consented); short perceived-control scale at T1', 'Learners accept AI errors (e.g. missing $4 transport) at high rates despite recourse'],
    ['**Contextual fidelity** (P4, H3)', 'Accuracy and fit of the localized content; perceived relevance; comprehension',
     'Community reviewer checklist before launch; relevance items at T1; comprehension check in module 1', 'Arm X feels more familiar but performs no better than Arm L'],
    ['**Ethical legitimacy**', 'Consent, authorized use of community knowledge, data handling, adverse events',
     'Partner agreement; consent log; adverse-event and complaint log; debrief interviews', 'Any unauthorized knowledge use or unresolved complaint'],
    ['**Feasible access** (P5, H4)', 'Reach, completion, drop-outs, interruptions, time and data cost by device/channel',
     'Platform logs; T0 device survey; cost diary (A, C); attendance (B)', 'Access gains without learning parity; phone users excluded from evidence'],
    ['**CEAU judgment** (P6)', 'Inter-rater agreement; rater time; incremental prediction of T2',
     'Two blind raters score CEAU and product separately; time per script', 'ICC < .70; CEAU adds no prediction beyond product + T1; > 10 min per script'],
], widths=[3.2, 4.4, 5.0, 4.9], size=8)

head('Measurement flow and analysis', before=8)
for t in [
    '**T0 baseline (no AI):** prior pricing knowledge, literacy/numeracy screen, device and connectivity survey, AI experience.',
    '**During instruction:** product (final price) and CEAU process evidence for each task; tutor logs; observation notes (Plan B) or discussion posts (Plan C).',
    '**T1 immediate, secure, no AI:** a parallel pricing task with a short spoken or written explanation; relevance, trust and control items.',
    '**T2 delayed, two weeks, no AI:** a new product and a changed cost (transport up) with explanation; brief interview with a sample.',
    '**Analysis:** arm effects on T1 and T2 adjusting for T0 (ANCOVA; mixed models for cohorts). P6: does the CEAU score improve prediction of T2 beyond product score and T1 (change in R²)? Rater agreement by ICC. Mechanisms through interviews and the relevance/agency items. Report null and negative results and differences by device and literacy (P2-RQ3).',
]:
    rich(d.add_paragraph(style='List Bullet'), t)

head('Set before any data (charter rule)', before=6)
rich(d.add_paragraph(), 'Pre-register outcomes, the T2 task, rubric anchors and the poor-fit thresholds above. Obtain the IRB determination, partner agreement and community co-design sign-off first. Raw or identifiable data never goes into git or email; it is stored where IRB approves.')

head('Decisions for Jim', before=6)
for q in ['Which plan(s): pilot B → main C, or another sequence?',
          'Which partner community and module first (GEI certificate pricing module?), and who reviews the localization?',
          'Are the draft thresholds (ICC ≥ .70, ≤ 10 min per script) acceptable, or should they be set from the pilot?',
          'Rename the charter’s conditions to G / L / X, or rename the plans (e.g. Format 1–3)?']:
    rich(d.add_paragraph(style='List Number'), q)

fp = sec.footer.paragraphs[0]; fp.text = 'Paper 2 delivery plans · v1 · 14 Dec 2026 · Sociomaterial CEAU Paper (internal draft)'
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for r in fp.runs: r.font.size = Pt(7.5); r.font.color.rgb = MUTEDc
d.save(OUT); print('saved', OUT)
