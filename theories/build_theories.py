"""Build the learning-theories briefing for the CEAU paper (Clark & Jim)."""
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = sys.argv[1]
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
MUTED = RGBColor(0x55, 0x60, 0x6E)

d = Document()
sec = d.sections[0]
sec.left_margin = sec.right_margin = Cm(2.3)
sec.top_margin = sec.bottom_margin = Cm(2.0)
st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.12
for name, size in (('Heading 1', 16), ('Heading 2', 13), ('Heading 3', 11.5)):
    h = d.styles[name]; h.font.name = 'Calibri'; h.font.size = Pt(size); h.font.color.rgb = NAVY; h.font.bold = True
    h.element.rPr.rFonts.set(qn('w:asciiTheme'), 'minorHAnsi') if False else None
    h.paragraph_format.space_before = Pt(14 if name == 'Heading 1' else 10); h.paragraph_format.space_after = Pt(4)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), hexcolor); tcPr.append(s)

def rich(p, text):
    """**bold** and *italic* markup."""
    import re
    for part in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if not part: continue
        if part.startswith('**'): r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith('*'): r = p.add_run(part[1:-1]); r.italic = True
        else: p.add_run(part)
    return p

def para(text, style=None, size=None, color=None, italic=False):
    p = d.add_paragraph(style=style); rich(p, text)
    for r in p.runs:
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
        if italic: r.italic = True
    return p

def bullets(items, style='List Bullet'):
    for t in items: rich(d.add_paragraph(style=style), t)

def callout(title, lines, fill='EAF1F8'):
    t = d.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0); shade(c, fill)
    p = c.paragraphs[0]; r = p.add_run(title); r.bold = True; r.font.color.rgb = NAVY
    for ln in lines:
        q = c.add_paragraph(style='List Bullet'); rich(q, ln)
    d.add_paragraph()

def table(header, rows, widths=None, size=9.5):
    t = d.add_table(rows=1, cols=len(header)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ''; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size); shade(c, 'DCE6F1')
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''; rich(cells[i].paragraphs[0], v)
            for r in cells[i].paragraphs[0].runs: r.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    d.add_paragraph()
    return t

def theory(name, source, core, ceau, caution):
    d.add_heading(name, level=3)
    para(f'*Key source:* {source}', size=10, color=MUTED)
    rich(d.add_paragraph(style='List Bullet'), f'**Core idea.** {core}')
    rich(d.add_paragraph(style='List Bullet'), f'**For CEAU.** {ceau}')
    rich(d.add_paragraph(style='List Bullet'), f'**Caution.** {caution}')

# ---------------- Title ----------------
t = d.add_paragraph(); r = t.add_run('Learning Theories Briefing'); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = NAVY
t = d.add_paragraph(); r = t.add_run('Bruner, Fink and other lenses for the sociomaterial CEAU paper'); r.font.size = Pt(13); r.font.color.rgb = MUTED
para('Prepared by Clark Jason Ngo for Jim O’Farrell  |  14 December 2026  |  Version 1  |  Reading note for both authors, not manuscript text', size=9.5, color=MUTED)

callout('Five things to take from this note', [
    '**“Scaffold” is Bruner’s word.** Wood, Bruner and Ross (1976) introduced scaffolding as temporary support from a more capable person that fades as the learner gains skill. CEAU’s “Create/Scaffold” stage uses the word in a reversed sense (the learner scaffolds the AI), so the manuscript should cite the 1976 paper and say how our use differs.',
    '**“Beyond Bloom” has a well-known predecessor.** Fink’s Taxonomy of Significant Learning (2003; revised 2013) already replaced Bloom’s hierarchy with six interacting dimensions. Citing Fink lets us claim a narrower, defensible novelty: evidence of judgment when AI does the producing.',
    '**There is now direct experimental evidence for the paper’s core worry.** In a randomized trial with nearly 1,000 high-school math students, unrestricted GPT-4 access raised practice scores but lowered later no-AI exam scores, while a guard-railed tutor largely removed the harm (Bastani et al., 2025, *PNAS*). This is the strongest educational anchor we have for P2 and for testing incremental validity.',
    '**Discovery and 20/80 have a serious counter-literature.** Cognitive load research (Sweller, 1988; Kirschner et al., 2006) argues novices learn better with strong guidance. Reviewers who know it will challenge CEAU’s light emphasis on Create; we should answer with productive failure (Kapur, 2008) and with the paper’s own caution that 20/80 is a heuristic.',
    '**Several theories give us ready-made rubric language.** SOLO (Biggs & Collis, 1982) for levels of explanation, Wiggins and McTighe’s six facets for “Understand”, and Chi and Wylie’s ICAP modes for engagement could all sharpen the CEAU rubric due from Clark.',
])

# ---------------- 1 Why ----------------
d.add_heading('1. Why these theories matter for our paper', level=1)
para('The paper began from Jim’s October proposal to go “beyond Bloom”, and Paper 1 now argues that a polished AI-assisted product does not show what a learner understands. CEAU (Create/Scaffold, Evaluate, Analyze, Understand & Refine) is presented as one candidate way to make judgment observable. Any education reviewer will place that claim against the learning theories they already know. This note summarizes the ones most likely to come up, says what each could add to the CEAU argument, and flags where each could hurt us if cited carelessly.')
para('Two ground rules from the charter still apply. Orlikowski’s sociomaterial tradition remains the anchor, and related traditions are acknowledged without merging their assumptions. And every source still goes through the Search Log and LibKey before it enters the manuscript. Nothing here has been added to the master draft.')

# ---------------- 2 Bruner ----------------
d.add_heading('2. Jerome Bruner (1915–2016)', level=1)
para('Bruner was a cognitive psychologist at Harvard and later Oxford and New York University. His work moved from cognition and discovery in the 1960s to culture and narrative in the 1990s, and both halves matter for us.')

d.add_heading('2.1 Discovery learning (1961)', level=2)
para('In “The Act of Discovery” (*Harvard Educational Review*, 1961) Bruner argued that learners understand and remember better when they rearrange evidence to reach an idea themselves, rather than receiving it ready-made. He also stressed that discovery depends on prior knowledge: it favors a prepared mind.')
para('**For CEAU:** the Evaluate and Analyze stages ask learners to find what the AI missed (the $4 transport cost in the charter’s mango example), which is a small act of discovery inside an AI-assisted task. **Caution:** “pure” unguided discovery has weak evidence (Mayer, 2004; Kirschner et al., 2006), so we should present CEAU as guided judgment, not discovery learning.')

d.add_heading('2.2 Spiral curriculum (1960)', level=2)
para('In *The Process of Education* Bruner proposed that core ideas be revisited repeatedly, each time at greater depth, and argued that any subject can be taught in some intellectually honest form at any stage of development.')
para('**For CEAU:** the spiral is a close analogue of Understand & Refine and of P7 (temporality). Pricing mangoes with AI and later pricing tomatoes without it is one turn of a spiral. It gives the temporal argument an education-native citation next to Kaplan and Orlikowski (2013).')

d.add_heading('2.3 Three modes of representation (1966)', level=2)
para('In *Toward a Theory of Instruction* Bruner described three ways people represent knowledge: **enactive** (through action), **iconic** (through images) and **symbolic** (through language and symbols). Learners often move from enactive to symbolic, but adults use all three.')
para('**For CEAU:** this is the strongest support in classic learning theory for the paper’s point about material access and fair evidence (P5, poor-fit criteria 4 and 5). A learner who shows judgment by doing a pricing task or explaining it by voice is using an enactive or spoken channel, not a lesser one. Requiring a written chat log privileges the symbolic mode.')

d.add_heading('2.4 Scaffolding (Wood, Bruner & Ross, 1976)', level=2)
para('The term “scaffolding” comes from a study of a tutor helping young children build a wooden pyramid puzzle (*Journal of Child Psychology and Psychiatry*, 17(2), 89–100). Scaffolding is help from a more capable person that lets a novice do what they could not do alone, and it is meant to be withdrawn as competence grows. The paper describes six tutor functions: recruiting interest, reducing the degrees of freedom, keeping direction, marking critical features, controlling frustration and demonstrating.')
callout('Why this matters directly', [
    'CEAU’s first stage is called **Create/Scaffold**. In Wood, Bruner and Ross, the *tutor* scaffolds the *learner*. In CEAU, the *learner* frames the task and directs the *AI*, and the AI’s output can in turn scaffold the learner.',
    'Reviewers in education will read “scaffold” in the 1976 sense. The manuscript should cite the source and add one sentence on how CEAU uses the term, or rename the stage.',
    'The idea of **fading** is useful: if AI is a scaffold, good design removes it over time. That is exactly what the delayed no-AI tasks in P6 and P7 test.',
], fill='FFF4E0')

d.add_heading('2.5 Culture and narrative (1990, 1996)', level=2)
para('In *Acts of Meaning* (1990) and *The Culture of Education* (1996) Bruner argued that learning is always situated in a culture, that people make sense of experience through narrative, and that teachers act on “folk pedagogies”: everyday assumptions about how others learn.')
para('**For CEAU:** this is a bridge from mainstream learning theory to the paper’s claims about contextual fidelity and community knowledge. It is not sociomaterial (Bruner centers meaning-making minds, not human–material entanglement), so it should be cited as a compatible educational tradition, in line with the charter’s rule on related traditions.')

# ---------------- 3 Fink ----------------
d.add_heading('3. Fink’s Taxonomy of Significant Learning', level=1)
para('L. Dee Fink introduced the taxonomy in *Creating Significant Learning Experiences* (2003; revised and updated edition 2013). It was explicitly written as a successor to Bloom’s cognitive taxonomy for higher education. Fink’s main move is that the categories are **relational and interactive, not hierarchical**: each kind of learning can strengthen the others, and a course that promotes all six is “significant”.')
table(['Dimension', 'What it means', 'Closest link to our paper'], [
    ['Foundational knowledge', 'Understanding and remembering information and ideas', 'The content the AI tutor supplies; easiest to fake with AI'],
    ['Application', 'Skills; critical, creative and practical thinking; managing projects', 'Analyze; the pricing decision itself'],
    ['Integration', 'Connecting ideas, disciplines, and school with everyday life', 'Transfer to a new product (P7); contextual fidelity (P4)'],
    ['Human dimension', 'Learning about oneself and others', 'Community knowledge holders; culturally legitimate judgment (poor-fit criterion 5)'],
    ['Caring', 'Developing new feelings, interests and values', 'Learner agency and motivation; not yet in our framework'],
    ['Learning how to learn', 'Becoming a better, self-directed learner; inquiry', 'Evaluate and Understand & Refine; calibrated trust in AI'],
], widths=[3.6, 6.0, 6.4])
d.add_heading('3.1 Integrated course design and “educative assessment”', level=2)
para('Fink pairs the taxonomy with integrated course design: start from situational factors, then align learning goals, feedback and assessment, and teaching and learning activities. His “educative assessment” has four parts: **forward-looking assessment** (tasks that mirror real future situations), **criteria and standards** made explicit, **self-assessment** by learners, and feedback that is **FIDeLity**: Frequent, Immediate, Discriminating and Loving.')
d.add_heading('3.2 What Fink gives us, and the risk', level=2)
bullets([
    '**Prior art for “beyond Bloom”.** Fink already argued that higher education needs more than Bloom’s cognitive ladder. If we don’t cite him, a reviewer will. Our narrower contribution is evidence of judgment when AI makes production cheap, which Fink (writing before GenAI) does not address.',
    '**A non-hierarchical precedent.** The manuscript says CEAU stages are not a universal cognitive hierarchy (ms ¶52). Fink is a well-known example of exactly that stance.',
    '**Forward-looking assessment is authentic assessment.** It supports our RQ3 language and the mango-style tasks.',
    '**Caution.** Fink’s taxonomy is a design framework with limited psychometric validation, and “caring” and “human dimension” are hard to assess. Cite it for framing, not as evidence that a design works.',
])

# ---------------- 4 Others ----------------
d.add_heading('4. Other learning theories worth knowing', level=1)
para('Grouped by the part of the CEAU argument they touch. Each entry gives the core idea, what it could add, and the caution.')

d.add_heading('4.1 Taxonomies of learning outcomes', level=2)
theory('Bloom’s taxonomy, original and revised', 'Bloom et al. (1956); Anderson & Krathwohl (2001)',
    'A hierarchy of cognitive processes. The 2001 revision renamed the levels as verbs (remember, understand, apply, analyze, evaluate, create), put **create at the top**, and added a separate knowledge dimension (factual, conceptual, procedural, metacognitive).',
    'CEAU’s sharpest contrast with the revised Bloom: when AI makes creating a first draft cheap, Create moves from the top of the ladder to the start of the task, and the scarce, assessable work becomes evaluating, analyzing and refining. That is the cleanest one-sentence version of “beyond Bloom”.',
    'Both drafts say Bloom remains a useful reference and is not disproved. Keep that wording; critics of “Bloom is dead” framing are many.')
theory('SOLO taxonomy', 'Biggs & Collis (1982)',
    'Classifies the *structure* of a learner’s answer: prestructural, unistructural, multistructural, relational and extended abstract.',
    'Ready-made levels for scoring explanations in the Evaluate, Analyze and Understand & Refine stages. A learner who names the missing transport cost is multistructural; one who explains how transport changes any price is relational; one who applies it to a new product and market is extended abstract.',
    'SOLO judges answers, not processes; we would still need CEAU’s process evidence alongside it.')
theory('Understanding by Design and the six facets', 'Wiggins & McTighe (2005)',
    'Backward design (start from the evidence you will accept) and six facets of understanding: explanation, interpretation, application, perspective, empathy and self-knowledge.',
    'Turns the vague “Understand” in Understand & Refine into observable facets. Backward design also matches the charter’s rule to set poor-fit thresholds before collecting data.',
    'A practitioner framework, not an empirical theory; use it for rubric language.')

d.add_heading('4.2 Social and situated learning', level=2)
theory('Zone of proximal development', 'Vygotsky (1978)',
    'Learning happens in the gap between what a learner can do alone and what they can do with help from a more knowledgeable other.',
    'If an AI tutor acts as the “more knowledgeable other”, the paper’s question becomes: what can the learner do once the help is gone? That is P6’s delayed no-AI test.',
    'Scaffolding (Wood et al., 1976) is often attributed to Vygotsky, but the term is not his. Cite them separately.')
theory('Situated learning and communities of practice', 'Lave & Wenger (1991)',
    'Learning is participation in a community’s practice; newcomers move from “legitimate peripheral participation” toward full membership.',
    'The closest education-native cousin of sociomateriality. It supports the paper’s community knowledge holders and the idea that a learner deferring to a local expert can be showing judgment.',
    'Different ontology from Orlikowski (social practice rather than social–material entanglement). Cite as related, not merged, per the charter.')
theory('Cognitive apprenticeship', 'Collins, Brown & Newman (1989)',
    'Makes expert thinking visible through modeling, coaching, scaffolding, articulation, reflection and exploration.',
    'Articulation and reflection are what Understand & Refine asks for; the method offers a tested vocabulary for making thinking visible.',
    'Assumes a human expert; the AI-as-coach case is untested.')

d.add_heading('4.3 Experience, engagement and self-regulation', level=2)
theory('Experiential learning cycle', 'Kolb (1984)',
    'Learning cycles through concrete experience, reflective observation, abstract conceptualization and active experimentation.',
    'A familiar picture of CEAU as a loop rather than a ladder: do the task, reflect on the AI’s output, form the rule, try it on a new product.',
    'Learning-styles claims built on Kolb are not supported; cite the cycle only.')
theory('ICAP framework', 'Chi & Wylie (2014)',
    'Four modes of engagement, predicted to produce increasing learning: Passive, Active, Constructive, Interactive.',
    'Accepting an AI answer is Passive or Active; critiquing and revising it is Constructive; challenging it in dialogue, or with a peer or educator, is Interactive. ICAP gives a published rationale for weighting Evaluate and Analyze.',
    'ICAP codes overt behavior; later studies show boundary conditions such as task complexity.')
theory('Metacognition and self-regulated learning', 'Flavell (1979); Zimmerman (2002)',
    'Learners plan, monitor and evaluate their own thinking; self-regulated learners set goals and adjust strategies.',
    'The paper’s “calibrated trust” (knowing when AI is useful, fallible, or should be overruled) is metacognitive monitoring. It also maps to Fink’s “learning how to learn”.',
    'Self-reports of metacognition are unreliable; observe it in decisions, as CEAU proposes.')

d.add_heading('4.4 Guidance, difficulty and offloading: the counter-literature', level=2)
theory('Cognitive load theory and the case against minimal guidance', 'Sweller (1988); Kirschner, Sweller & Clark (2006); Kalyuga et al. (2003)',
    'Working memory is limited, so novices learn best from explicit guidance and worked examples. Minimal-guidance methods (discovery, problem-based, inquiry) are argued to be less effective for novices. The “expertise reversal effect” says guidance that helps novices can hinder experts.',
    'The strongest challenge to CEAU’s 20/80 emphasis and to any reading of CEAU as discovery learning. It also offers a reply: AI output can work like a worked example in Create, and the critique stages fit learners with enough prior knowledge.',
    'This literature is contested (see the 2007 replies in *Educational Psychologist*), but reviewers take it seriously. Address it, don’t ignore it.')
theory('Productive failure', 'Kapur (2008)',
    'Struggling with a complex problem before instruction can produce better conceptual understanding and transfer, even when the first attempts fail.',
    'A counterweight to cognitive load theory and a rationale for asking learners to wrestle with an AI answer before being told what is wrong with it.',
    'Effects depend on careful design and later consolidation; it is not permission for unguided tasks.')
theory('Desirable difficulties and retrieval practice', 'Bjork (1994); Roediger & Karpicke (2006)',
    'Conditions that make learning feel harder (spacing, retrieval, variation) often improve long-term retention. Testing is itself a powerful learning event.',
    'Supports the delayed no-AI tasks in P6 and P7, and warns that AI which removes all difficulty may raise performance now and lower learning later.',
    'Repeated testing changes learning, so Paper 2 must separate transfer from practice effects, as the manuscript already notes (ms ¶65).')
theory('Cognitive offloading', 'Risko & Gilbert (2016)',
    'People offload thinking to the body or the world (notes, phones, now AI) when they believe it is more efficient, and those beliefs are often miscalibrated.',
    'A cognitive-science mechanism for P2 (redistribution of cognitive work) and for calibrated trust.',
    'A review of offloading in general, not of learning with GenAI.')
callout('New direct evidence: Bastani et al. (2025)', [
    'Randomized trial in a Turkish high school (Fall 2023), nearly 1,000 math students. One group had a GPT-4 chat interface (“GPT Base”), another a tutor version with guardrails (“GPT Tutor”).',
    'During AI-assisted practice, GPT Base students scored 48% higher and GPT Tutor students 127% higher than controls. On a later exam without AI, GPT Base students scored **17% lower** than controls; GPT Tutor students scored about the same as controls.',
    'This is close to a real-world test of our P2 and P6 logic: AI-assisted products overstated learning, and design (guardrails) changed the outcome. It is math in one school, so it supports the mechanism rather than generalizing to our settings.',
    'Suggest adding it to Stream 5 (education and assessment) after a full-text check.',
], fill='EAF6EC')

d.add_heading('4.5 A note on connectivism', level=2)
para('Siemens (2005) proposed connectivism, learning as forming connections across networks of people and technology, as a theory for the digital age. It sounds close to our argument, but it is widely criticized as underspecified and lacks empirical support. If a reviewer raises it, acknowledge it and explain that the paper uses Orlikowski’s more developed sociomaterial tradition.')

# ---------------- 5 Comparison ----------------
d.add_heading('5. At a glance', level=1)
table(['Theory', 'Hierarchy?', 'Main use for CEAU', 'Risk if cited carelessly'], [
    ['Bloom, revised (2001)', 'Yes', 'The contrast: Create moves from top to start', '“Bloom is obsolete” claims'],
    ['Fink (2003/2013)', 'No, relational', 'Prior art for going beyond Bloom', 'Looks like we missed it if uncited'],
    ['Bruner: discovery, spiral, modes', 'No', 'Discovery in Evaluate; spiral for P7; modes for P5', 'Discovery critiqued for novices'],
    ['Wood, Bruner & Ross (1976)', 'No', 'Source of “scaffold”; fading', 'Our use of “scaffold” is reversed'],
    ['SOLO (1982)', 'Yes, by structure', 'Rubric levels for explanations', 'Judges answers, not process'],
    ['Wiggins & McTighe (2005)', 'No', 'Six facets to define “Understand”', 'Practitioner, not empirical'],
    ['Vygotsky (1978)', 'No', 'AI as “more knowledgeable other”', 'Scaffolding misattributed to him'],
    ['Lave & Wenger (1991)', 'No', 'Community knowledge, peripheral participation', 'Different ontology from Orlikowski'],
    ['Kolb (1984)', 'Cycle', 'CEAU as a loop', 'Learning-styles baggage'],
    ['ICAP (2014)', 'Yes, by engagement', 'Why Evaluate/Analyze carry weight', 'Codes overt behavior only'],
    ['Cognitive load (1988, 2006)', 'n/a', 'Challenge to 20/80; AI as worked example', 'Must be answered, not ignored'],
    ['Productive failure (2008)', 'n/a', 'Rationale for struggling with AI output', 'Depends on design'],
    ['Bjork; Roediger & Karpicke', 'n/a', 'Delayed no-AI tests; difficulty helps', 'Practice effects in Paper 2'],
    ['Risko & Gilbert (2016); Bastani et al. (2025)', 'n/a', 'Mechanism and RCT evidence for P2/P6', 'One school, one subject'],
], widths=[4.2, 2.2, 5.0, 4.6], size=9)

# ---------------- 6 Recommendations ----------------
d.add_heading('6. Suggestions for the manuscript (for discussion)', level=1)
para('The manuscript is already near the 7,000-word ceiling, so most of these are one or two sentences, or a single citation, rather than new sections.')
bullets([
    '**Cite Wood, Bruner and Ross (1976) where “Create/Scaffold” is defined**, with one sentence on how CEAU’s use differs. Or decide together whether to rename the stage.',
    '**Position the contribution against the revised Bloom and Fink** in §3.5 or §5: Fink already went beyond Bloom’s hierarchy; CEAU’s distinct claim is about evidence of judgment when AI does the producing.',
    '**Add Bastani et al. (2025) to Stream 5** as the clearest experimental evidence that AI-assisted performance can overstate learning, and Risko and Gilbert (2016) as the mechanism behind P2.',
    '**Answer cognitive load theory in one paragraph** where 20/80 is discussed: novices may need more guided Create work; productive failure offers the counter-case; the heuristic stays unvalidated.',
    '**Borrow SOLO or the six facets for the CEAU rubric** (Clark’s deliverable), and say so in §5 rather than presenting rubric levels as new.',
    '**Mention Bruner’s modes of representation where P5 and poor-fit criterion 4 discuss voice and practical evidence.** It shows the point is grounded in learning theory, not only in access.',
    '**Keep Lave and Wenger, Bruner (1996) and connectivism as related, not merged**, matching the charter’s rule on related traditions.',
])

d.add_heading('7. Questions for Jim', level=1)
bullets([
    'Should the paper keep the name “Create/Scaffold”, given its established meaning in Wood, Bruner and Ross (1976)?',
    'Do you want Fink in the literature review as prior art, or only in the discussion of contributions?',
    'Is Bastani et al. (2025) in scope for a business-education journal, or should it sit only in Paper 2’s rationale?',
    'Which of these should go into the Search Log now, so they can be verified with LibKey before the 18 December integration?',
], style='List Number')

# ---------------- References ----------------
d.add_heading('References', level=1)
para('APA 7. Entries marked † had their bibliographic details checked online on 14 December 2026; the rest are standard citations to be confirmed through LibKey before any use in the manuscript.', size=9.5, color=MUTED, italic=True)
refs = [
 'Anderson, L. W., & Krathwohl, D. R. (Eds.). (2001). *A taxonomy for learning, teaching, and assessing: A revision of Bloom’s taxonomy of educational objectives.* Longman.',
 '† Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., & Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *Proceedings of the National Academy of Sciences, 122*(26), e2422633122. https://doi.org/10.1073/pnas.2422633122',
 'Biggs, J. (1996). Enhancing teaching through constructive alignment. *Higher Education, 32*(3), 347–364. https://doi.org/10.1007/BF00138871',
 'Biggs, J. B., & Collis, K. F. (1982). *Evaluating the quality of learning: The SOLO taxonomy.* Academic Press.',
 'Bjork, R. A. (1994). Memory and metamemory considerations in the training of human beings. In J. Metcalfe & A. P. Shimamura (Eds.), *Metacognition: Knowing about knowing* (pp. 185–205). MIT Press.',
 'Bloom, B. S., Engelhart, M. D., Furst, E. J., Hill, W. H., & Krathwohl, D. R. (1956). *Taxonomy of educational objectives: Handbook I. Cognitive domain.* David McKay.',
 'Bruner, J. S. (1960). *The process of education.* Harvard University Press.',
 '† Bruner, J. S. (1961). The act of discovery. *Harvard Educational Review, 31*(1), 21–32.',
 'Bruner, J. S. (1966). *Toward a theory of instruction.* Belknap Press of Harvard University Press.',
 'Bruner, J. (1990). *Acts of meaning.* Harvard University Press.',
 'Bruner, J. (1996). *The culture of education.* Harvard University Press.',
 '† Chi, M. T. H., & Wylie, R. (2014). The ICAP framework: Linking cognitive engagement to active learning outcomes. *Educational Psychologist, 49*(4), 219–243. https://doi.org/10.1080/00461520.2014.965823',
 'Collins, A., Brown, J. S., & Newman, S. E. (1989). Cognitive apprenticeship: Teaching the crafts of reading, writing, and mathematics. In L. B. Resnick (Ed.), *Knowing, learning, and instruction: Essays in honor of Robert Glaser* (pp. 453–494). Erlbaum.',
 '† Fink, L. D. (2013). *Creating significant learning experiences: An integrated approach to designing college courses* (Rev. and updated ed.). Jossey-Bass. (First edition 2003.)',
 'Flavell, J. H. (1979). Metacognition and cognitive monitoring: A new area of cognitive–developmental inquiry. *American Psychologist, 34*(10), 906–911. https://doi.org/10.1037/0003-066X.34.10.906',
 'Kalyuga, S., Ayres, P., Chandler, P., & Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist, 38*(1), 23–31. https://doi.org/10.1207/S15326985EP3801_4',
 '† Kapur, M. (2008). Productive failure. *Cognition and Instruction, 26*(3), 379–424. https://doi.org/10.1080/07370000802212669',
 '† Kirschner, P. A., Sweller, J., & Clark, R. E. (2006). Why minimal guidance during instruction does not work: An analysis of the failure of constructivist, discovery, problem-based, experiential, and inquiry-based teaching. *Educational Psychologist, 41*(2), 75–86. https://doi.org/10.1207/s15326985ep4102_1',
 'Kolb, D. A. (1984). *Experiential learning: Experience as the source of learning and development.* Prentice Hall.',
 'Lave, J., & Wenger, E. (1991). *Situated learning: Legitimate peripheral participation.* Cambridge University Press.',
 'Mayer, R. E. (2004). Should there be a three-strikes rule against pure discovery learning? *American Psychologist, 59*(1), 14–19. https://doi.org/10.1037/0003-066X.59.1.14',
 '† Risko, E. F., & Gilbert, S. J. (2016). Cognitive offloading. *Trends in Cognitive Sciences, 20*(9), 676–688. https://doi.org/10.1016/j.tics.2016.07.002',
 'Roediger, H. L., III, & Karpicke, J. D. (2006). Test-enhanced learning: Taking memory tests improves long-term retention. *Psychological Science, 17*(3), 249–255. https://doi.org/10.1111/j.1467-9280.2006.01693.x',
 'Siemens, G. (2005). Connectivism: A learning theory for the digital age. *International Journal of Instructional Technology and Distance Learning, 2*(1), 3–10.',
 'Sweller, J. (1988). Cognitive load during problem solving: Effects on learning. *Cognitive Science, 12*(2), 257–285. https://doi.org/10.1207/s15516709cog1202_4',
 'Vygotsky, L. S. (1978). *Mind in society: The development of higher psychological processes* (M. Cole, V. John-Steiner, S. Scribner, & E. Souberman, Eds.). Harvard University Press.',
 'Wiggins, G., & McTighe, J. (2005). *Understanding by design* (Expanded 2nd ed.). ASCD.',
 '† Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. *Journal of Child Psychology and Psychiatry, 17*(2), 89–100. https://doi.org/10.1111/j.1469-7610.1976.tb00381.x',
 'Zimmerman, B. J. (2002). Becoming a self-regulated learner: An overview. *Theory Into Practice, 41*(2), 64–70. https://doi.org/10.1207/s15430421tip4102_2',
]
for rf in refs:
    p = rich(d.add_paragraph(), rf)
    p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0)
    for r in p.runs: r.font.size = Pt(10)

# footer
fp = sec.footer.paragraphs[0]; fp.text = 'Learning Theories Briefing · v1 · 14 Dec 2026 · Sociomaterial CEAU Paper (internal)'
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for r in fp.runs: r.font.size = Pt(8.5); r.font.color.rgb = MUTED
d.save(OUT)
print('saved', OUT)
