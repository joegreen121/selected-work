"""Marker library: the surface patterns that distinguish LLM prose from human prose.

Every marker carries
  id          short name used in reports and in the learned weight table
  group       family of related markers (used for the per-group score bars)
  pattern     compiled regex, matched case-insensitively unless stated
  affinity    which writer the marker points at: claude, claude_code, gpt, any
  why         one line the report shows the reader
  fix         instruction the rewriter follows when it sees this marker
  prior       fallback log-odds weight, used only until calibration overwrites it

Sources for the lexical groups
  Kobak et al., Science Advances 11, eadt3813 (2025), "excess vocabulary" in
    15.3M PubMed abstracts -- data/kobak_excess_words.csv, 407 style words.
  Juzek & Ward, COLING 2025, 21 focal words overused by ChatGPT.
  The phrase, punctuation and discourse markers were measured on the local
    corpora (see docs/METHOD.md): 5.3M words of Claude output on this machine
    against 212k words of pre-2020 human scientific writing.
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

# --------------------------------------------------------------------------
# Lexicons
# --------------------------------------------------------------------------

# Loaded from the Kobak et al. supplementary list; used as a rate feature.
def load_kobak_style_words():
    path = os.path.join(DATA, "kobak_excess_words.csv")
    words = set()
    if not os.path.exists(path):
        return words
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("type") == "style":
                words.add(row["word"].strip().lower())
    # these are too common in ordinary scientific English to count as excess
    too_common = {
        "across", "both", "between", "during", "despite", "however", "into",
        "like", "need", "research", "role", "these", "this", "their", "through",
        "were", "while", "within", "using", "based", "analysis", "approach",
        "findings", "observed", "conducted", "demonstrated", "identified",
        "including", "involves", "potential", "primary", "specifically",
        "typically", "various", "revealed", "reveals", "offer", "offers",
        "hold", "holds", "remains", "serves", "distinct", "complex",
        "conditions", "challenge", "challenges", "limitations", "individuals",
        "techniques", "strategies", "initially", "subsequently", "statement",
        "declare", "declared", "announced", "linked", "leading", "primarily",
        "presents", "exhibit", "exhibits", "exhibited", "exhibiting", "promise",
        "employed", "employs", "employing", "precise", "substantial", "swift",
    }
    return words - too_common


KOBAK_STYLE = load_kobak_style_words()

# The hardest-hitting lexical tells: flagged individually, not just counted.
HOT_WORDS = [
    "delve", "delves", "delving", "delved",
    "underscore", "underscores", "underscored", "underscoring",
    "pivotal", "intricate", "intricacies", "intricately",
    "multifaceted", "nuanced", "nuance",
    "showcase", "showcases", "showcasing", "showcased",
    "realm", "realms", "landscape", "landscapes",
    "meticulous", "meticulously", "robust", "robustly",
    "leverage", "leverages", "leveraging", "leveraged",
    "seamless", "seamlessly", "holistic", "holistically",
    "comprehensive", "crucial", "crucially", "vital", "paramount",
    "testament", "tapestry", "myriad", "plethora",
    "navigate", "navigating", "foster", "fosters", "fostering",
    "groundbreaking", "cutting-edge", "state-of-the-art", "paradigm",
    "transformative", "unprecedented", "unparalleled", "invaluable",
    "elucidate", "elucidates", "elucidating",
    "harness", "harnesses", "harnessing",
    "illuminate", "illuminates", "illuminating",
    "unveil", "unveils", "unveiling", "unlock", "unlocks", "unlocking",
    "embark", "embarking", "journey", "beacon", "cornerstone", "bedrock",
    "burgeoning", "ever-evolving", "rapidly evolving", "fast-paced",
    "game-changer", "deep dive", "key takeaway", "actionable",
    "synergy", "synergies", "streamline", "streamlines", "streamlining",
    "optimize", "optimizes", "optimizing", "empower", "empowers",
    "resonate", "resonates", "align", "aligns", "alignment",
    "noteworthy", "commendable", "remarkable", "profound", "profoundly",
    "stark", "starkly", "compelling", "formidable", "impactful",
    "interplay", "nexus", "spectrum", "trajectory", "ecosystem",
]

# Words a hedging model reaches for when it has nothing to say.
VAGUE_QUANTIFIERS = [
    "various", "numerous", "several key", "a wide range of", "a variety of",
    "a number of", "many different", "countless", "a host of", "an array of",
    "significant", "significantly", "substantial", "substantially",
    "considerable", "considerably", "notable", "notably", "markedly",
]


def _c(pat, flags=re.I):
    return re.compile(pat, flags)


# --------------------------------------------------------------------------
# Marker table
# --------------------------------------------------------------------------
MARKERS = []


def M(mid, group, pattern, affinity, why, fix, prior=0.5, flags=re.I):
    MARKERS.append({
        "id": mid,
        "group": group,
        "pattern": _c(pattern, flags),
        "affinity": affinity,
        "why": why,
        "fix": fix,
        "prior": prior,
    })


# ---- 1. filler openers and metadiscourse --------------------------------
M("filler_worth_noting", "filler",
  r"\b(it(?:'s| is| would be)\s+(?:worth|important|essential|crucial|useful|helpful)\s+"
  r"(?:noting|to note|to mention|to remember|to consider|to point out|to highlight)|"
  r"worth noting that|important to note that)\b",
  "any",
  "Filler opener. The sentence says the same thing without it.",
  "Delete the opener and start with the claim itself.",
  1.6)

M("filler_sentence_adverb", "filler",
  r"(?:^|(?<=[.!?]\s))(Notably|Importantly|Interestingly|Crucially|Significantly|"
  r"Remarkably|Strikingly|Essentially|Fundamentally|Ultimately|Indeed|Moreover|"
  r"Furthermore|Additionally|Consequently|Nevertheless|Nonetheless|Therefore|"
  r"Thus|Hence|Overall|Notwithstanding),",
  "any",
  "Stock sentence-initial adverb. LLMs use these to glue sentences that are already in order.",
  "Cut the adverb, or replace it with the actual logical link (because, but, so).",
  0.7, re.M)

M("meta_this_section", "filler",
  r"\b(in this (?:section|article|paper|post|guide|chapter)|below,? we|"
  r"this (?:section|article|paper|post) (?:will |aims to )?(?:explore|examine|discuss|outline|cover)|"
  r"we(?:'ll| will) (?:explore|examine|discuss|dive into|take a look at|walk through))\b",
  "gpt",
  "Signposting the reader through the document, which research papers rarely do.",
  "Delete; let the content stand, or state the result directly.",
  1.0)

M("meta_in_summary", "filler",
  r"\b(in (?:summary|conclusion)|to sum (?:up|marise)|to summarize|"
  r"in essence|at its core|at the end of the day|the bottom line|"
  r"taken together,? (?:these|the) (?:findings|results|data) (?:suggest|indicate|show))\b",
  "any",
  "Closure formula. AI output nearly always ends a block with one.",
  "Drop the formula and give the conclusion as a plain statement.",
  1.1)

# ---- 2. contrast and negation frames ------------------------------------
M("frame_not_just", "frame",
  r"(?:\bnot|n['’]t) (?:just|only|merely|simply)\b[^.;:]{3,70}?"
  r"(?:\bbut\b|\bit(?:['’]s| is)\b|[—–]\s*it\b)",
  "any",
  "The 'not just X but Y' frame. It is the single most reliable LLM sentence shape.",
  "State Y directly. If X matters, make it a separate sentence.",
  1.9)

M("frame_isnt_about", "frame",
  r"\b(?:is|are|was|were)n't (?:about|just about|only about)\b[^.;:]{3,60}?[,;]?\s*(?:it(?:'s| is)|they(?:'re| are))\b",
  "any",
  "Mirrored negation ('it isn't X, it's Y'). A rhetorical move, not an argument.",
  "Keep only the positive claim.",
  1.9)

M("frame_rather_than", "frame",
  r"\brather than (?:being |simply |just )?\b[^.;:]{3,60}?,\s",
  "any",
  "'Rather than X, Y' used as decoration rather than a real contrast.",
  "If both sides matter, say both plainly; if not, delete the X side.",
  0.8)

M("frame_far_from", "frame",
  r"\b(far from (?:being|a|an|the)|more than (?:just|simply|merely))\b",
  "any",
  "Set-up phrase that builds suspense instead of stating the finding.",
  "Replace with the finding.",
  1.1)

M("frame_while_also", "frame",
  r"\bwhile (?:also |simultaneously )?(?:ensuring|maintaining|preserving|providing|"
  r"offering|allowing|enabling|avoiding|minimizing|maximizing)\b",
  "any",
  "'...while also ensuring...' balance clause. Adds no information.",
  "Split into two statements, or delete the clause.",
  1.4)

# ---- 3. participial tails ----------------------------------------------
M("tail_participle", "tail",
  r",\s+(?:thereby\s+|thus\s+)?(highlighting|underscoring|emphasi[sz]ing|showcasing|"
  r"demonstrating|illustrating|reflecting|ensuring|enabling|allowing|offering|"
  r"providing|paving|unlocking|driving|fostering|reinforcing|suggesting|indicating|"
  r"making it|rendering it|leading to|resulting in|contributing to|serving as|"
  r"positioning|setting the stage|opening the door)\b",
  "any",
  "Participial tail bolted onto the end of a sentence to editorialise about it.",
  "Cut the tail, or turn it into its own sentence with a stated subject.",
  1.7)

M("tail_which_in_turn", "tail",
  r",\s+which(?:,| in turn,?| ultimately| further)? (?:highlights|underscores|suggests|"
  r"demonstrates|reflects|means|allows|enables|ensures|contributes|points to)\b",
  "any",
  "'..., which in turn highlights...' chain. Commentary on the sentence instead of content.",
  "Delete the clause or make the point directly in a new sentence.",
  1.4)

# ---- 4. triads and parallelism -----------------------------------------
M("triad_adjectives", "triad",
  r"\b(\w+(?:ly)?),\s+(\w+(?:ly)?),?\s+and\s+(\w+(?:ly)?)\b(?=\s+(?:\w+\s+){0,4}"
  r"(?:approach|method|framework|strategy|system|process|analysis|data|results|design|model))",
  "any",
  "Three-adjective run before a noun. The rule of three is an LLM reflex.",
  "Keep the one adjective that carries information.",
  1.2)

M("triad_clauses", "triad",
  r"\b(?:is|are|was|were|provides|offers|enables|allows|requires|involves)\s+"
  r"[^.;:]{5,40},\s+[^.;:]{5,40},\s+and\s+[^.;:]{5,40}[.;]",
  "any",
  "Three parallel items in a single sentence, evenly weighted.",
  "Say the item that matters; put the rest in a list only if each is needed.",
  0.9)

# ---- 5. nominalisation and padding -------------------------------------
M("nominalisation", "padding",
  r"\b(the (?:utilization|utilisation|implementation|application|incorporation|"
  r"integration|optimization|optimisation|facilitation|exploration|identification|"
  r"determination|characterization|characterisation) of)\b",
  "any",
  "Noun-heavy phrase where a verb would do.",
  "Use the verb: 'we used', 'we applied', 'we measured'.",
  1.0)

M("padding_plays_role", "padding",
  r"\bplays? (?:a |an )?(?:key|crucial|critical|vital|central|pivotal|important|"
  r"significant|major)?\s*role\b",
  "any",
  "'plays a crucial role in' - the standard LLM way to assert importance without a mechanism.",
  "Name what it actually does: binds, cleaves, inhibits, raises, delays.",
  1.5)

M("padding_in_order_to", "padding",
  r"\bin order to\b",
  "any",
  "Three words where one ('to') works.",
  "Replace with 'to'.",
  0.5)

M("padding_when_it_comes", "padding",
  r"\b(when it comes to|in terms of|with respect to the fact that|"
  r"due to the fact that|the fact that the)\b",
  "any",
  "Prepositional padding.",
  "Rewrite around the noun, or delete.",
  0.9)

M("padding_serve_as", "padding",
  r"\b(serves? as a|acts? as a|functions? as a|stands? as a|represents? a)\s+"
  r"(?:key|critical|crucial|valuable|powerful|useful|important|promising)?\b",
  "any",
  "Linking verb plus abstract noun instead of a verb that says what happens.",
  "Use a concrete verb.",
  1.0)

# ---- 6. intensifiers and vague quantity --------------------------------
M("intensifier_empty", "vague",
  r"\b(truly|incredibly|remarkably|profoundly|deeply|extremely|exceptionally|"
  r"particularly striking|quite striking|rather remarkable|absolutely|undeniably|"
  r"unquestionably|vastly|immensely)\b",
  "any",
  "Intensifier with nothing behind it.",
  "Delete it, or give the number that makes the point.",
  1.0)

M("vague_quantifier", "vague",
  r"\b(a wide range of|a variety of|a number of|a host of|an array of|"
  r"numerous|countless|a plethora of|a myriad of|several key|many different)\b",
  "any",
  "Quantity without a quantity.",
  "Give the count, or name the items.",
  1.1)

M("vague_significant", "vague",
  r"\b(significantly|substantially|considerably|dramatically|markedly)\s+"
  r"(?:increased|decreased|improved|reduced|enhanced|higher|lower|better|worse|more|less)\b",
  "any",
  "A size claim with no size. In a paper this needs a number and a test.",
  "Give the effect size, n, and the test, or say 'higher' without the adverb.",
  0.9)

# ---- 7. punctuation habits ---------------------------------------------
M("em_dash_rhetoric", "punct",
  "[—–]",
  "claude",
  "Em or en dash. Claude reaches for it as a rhetorical pause far more often than human authors in this field.",
  "Use a comma, a colon, or a full stop.",
  0.6, 0)

M("colon_dramatic", "punct",
  r"(?:^|(?<=[.!?]\s))(?:The (?:result|problem|answer|catch|reason|point|issue|"
  r"takeaway|upshot)|One thing is clear|Here(?:'s| is) (?:the|what|why)|"
  r"The bottom line):",
  "any",
  "Dramatic colon drop. A blog move, not a paper move.",
  "Write the sentence out.",
  1.5, re.M)

M("rhetorical_question", "punct",
  r"(?:^|(?<=[.!?]\s))(?:Why|What|How|So what|But what|And what)\b[^.?!]{5,90}\?",
  "any",
  "Rhetorical question used as a heading or transition.",
  "Answer it in a statement and delete the question.",
  1.2, re.M)

M("triple_dot_trailing", "punct", r"\.\.\.", "any",
  "Trailing ellipsis in expository prose.",
  "End the sentence.",
  0.4, 0)

# ---- 8. second person and coaching -------------------------------------
M("coach_second_person", "voice",
  r"\b(you(?:'ll| will| can| might| may| should| need to| want to)|let(?:'s| us)\b|"
  r"think of (?:it|this) as|imagine (?:a|an|that|if)|picture this|"
  r"consider this|here(?:'s| is) the thing)\b",
  "any",
  "Coaching the reader. Scientific prose does not address the reader like this.",
  "Rewrite in the third person, or in the first person plural used in papers.",
  1.3)

M("voice_i_will", "voice",
  r"(?:^|(?<=[.!?]\s))(?:I(?:'ll| will| can| have| am going to)|Let me|I'd be happy to|"
  r"I hope (?:this|that)|Feel free to)\b",
  "claude_code",
  "Assistant voice: the model narrating what it is about to do.",
  "Delete; this belongs in a chat window, not in a document.",
  2.2, re.M)

M("voice_agreement_open", "voice",
  r"(?:^|(?<=[.!?]\s))(?:You(?:'re| are) (?:absolutely )?right|Good (?:catch|question|point)|"
  r"Great (?:question|point|idea)|Exactly|Correct[.,]|Fair (?:enough|point)|"
  r"That(?:'s| is) (?:right|correct|a good)|Certainly|Sure[!,]|Of course[!,]|Absolutely[!,])",
  "claude_code",
  "Conversational agreement opener. A chat artefact left in the text.",
  "Delete the whole opener.",
  2.6, re.M)

M("voice_done_status", "voice",
  r"(?:^|(?<=[.!?]\s))(?:Done\.|All set\.|That(?:'s| is) it\.|Perfect[.!]|"
  r"Here(?:'s| is) what (?:I|we) (?:did|found|changed)|"
  r"(?:I|We) (?:ran|checked|verified|confirmed|fixed|added|removed|updated) )",
  "claude_code",
  "Work-report phrasing from an agent session.",
  "Rewrite as a statement about the work, not about the worker.",
  1.8, re.M)

# ---- 9. ChatGPT house style -------------------------------------------
M("gpt_opener_polite", "gpt_style",
  r"(?:^|(?<=[.!?]\s))(?:Certainly!|Absolutely!|Of course!|Sure thing!|Great question!|"
  r"I'd be glad to|Happy to help|No problem!)",
  "gpt",
  "Service-desk opener.",
  "Delete.",
  2.8, re.M)

M("gpt_dive_in", "gpt_style",
  r"\b(let(?:'s| us) (?:dive in|dive into|take a (?:closer )?look|break (?:it|this) down|"
  r"explore|unpack)|deep dive into|dive deeper into|a closer look at)\b",
  "gpt",
  "'Let's dive in' register.",
  "Delete, or replace with the heading of what follows.",
  2.2)

M("gpt_takeaways", "gpt_style",
  r"\b(key takeaways?|takeaway:|pros and cons|at a glance|tl;?dr|"
  r"in a nutshell|rule of thumb|best practices?)\b",
  "gpt",
  "Content-marketing furniture.",
  "Remove the label; keep only content a reader of a paper would expect.",
  2.0)

M("gpt_today_world", "gpt_style",
  r"\b(in today's (?:fast-paced|rapidly evolving|digital|modern|ever-changing)|"
  r"in the (?:modern|current) (?:era|age|landscape)|"
  r"in an era (?:of|where)|as technology (?:advances|evolves))\b",
  "gpt",
  "Essay-mill opening clause.",
  "Delete the whole clause and start with the subject.",
  2.6)

M("gpt_hope_helps", "gpt_style",
  r"\b(i hope this helps|hope that helps|let me know if you(?:'d| would) like|"
  r"feel free to (?:ask|reach out)|if you have any (?:other )?questions)\b",
  "gpt",
  "Sign-off left in from a chat answer.",
  "Delete.",
  3.0)

M("gpt_as_an_ai", "gpt_style",
  r"\b(as an ai(?: language model)?|i(?:'m| am) an ai|i don't have personal|"
  r"i cannot provide|as a large language model)\b",
  "gpt",
  "Explicit model self-reference.",
  "Delete the sentence.",
  3.5)

M("emoji_bullet", "gpt_style",
  "[✅❌⭐✨⚠️\U0001f680\U0001f4a1\U0001f389\U0001f525\U0001f44d\U0001f50d\U0001f4ca\U0001f4c8\U0001f3af\U0001f527\U0001f4dd]",
  "any",
  "Emoji used as a bullet or status marker.",
  "Remove. Use words.",
  2.4, 0)

M("arrow_glyph", "gpt_style", "[→⇒←•](?!\\s*$)", "claude_code",
  "Arrow or bullet glyph inside prose: agent-report formatting.",
  "Write the relation in words.",
  1.2, 0)

# ---- 10. hedging stacks ------------------------------------------------
M("hedge_stack", "hedge",
  r"\b(may potentially|might potentially|could potentially|may possibly|"
  r"could possibly|appears? to (?:potentially|possibly)|"
  r"suggests? that it (?:may|might|could)|it (?:is|seems) (?:possible|plausible) that|"
  r"one could argue|arguably)\b",
  "claude",
  "Two hedges stacked. One is enough; two mean the claim was never checked.",
  "Keep a single hedge and state the evidence, or drop the claim.",
  1.5)

M("hedge_both_sides", "hedge",
  r"\b(while (?:it(?:'s| is) true that|there (?:is|are))|on (?:the )?one hand|"
  r"on the other hand|that (?:said|being said)|however,? it(?:'s| is) (?:also )?"
  r"(?:important|worth)|striking? a balance)\b",
  "claude",
  "Both-sides balancing move, used to avoid committing.",
  "Commit to the claim the data support, and state the limit separately.",
  1.4)

M("hedge_nuance", "hedge",
  r"\b(the (?:reality|truth) is (?:more )?(?:nuanced|complex|complicated)|"
  r"it(?:'s| is) (?:more )?(?:nuanced|complicated) than that|"
  r"the answer (?:is|lies) somewhere in between|"
  r"there(?:'s| is) no (?:one-size-fits-all|single|simple) answer)\b",
  "claude",
  "'It's more nuanced than that' - an assertion of sophistication, not a finding.",
  "Say what the complication is, concretely.",
  1.8)

# ---- 11. assertion without source --------------------------------------
M("claim_widely", "sourceless",
  r"\b(it is (?:widely |generally |now )?(?:known|accepted|recognized|recognised|"
  r"believed|understood|established) that|studies have shown that|"
  r"research (?:has shown|suggests|indicates) that|experts (?:agree|believe)|"
  r"growing body of (?:evidence|work|literature)|increasingly (?:clear|evident|recognized))\b",
  "any",
  "Appeal to the literature with no citation attached.",
  "Cite the specific paper, or delete the claim.",
  1.6)

M("claim_superlative", "sourceless",
  r"\b(one of the most|the most (?:important|significant|promising|powerful|critical)|"
  r"a major breakthrough|revolutioni[sz]e[sd]?|the first (?:of its kind|to ever))\b",
  "any",
  "Superlative with no comparison behind it.",
  "Say what it does better and by how much, or drop the superlative.",
  1.4)

# ---- 12. structural / formatting tells ---------------------------------
M("bold_label_runin", "format",
  r"(?:^|\n)\s*(?:[-*+]|\d+[.)])?\s*\*\*[^*\n]{2,40}\*\*\s*[:—-]",
  "claude_code",
  "Bold label followed by a colon at the start of a list item: the agent report format.",
  "Write the item as a sentence.",
  1.9, 0)

M("header_question", "format",
  r"(?:^|\n)#{1,6}\s+(?:Why|What|How|When|Which|Where)\b[^\n]{0,80}\??",
  "gpt",
  "Question used as a section heading.",
  "Use a noun phrase that names the content.",
  1.3, 0)

M("parallel_bullets", "format",
  r"(?:\n\s*[-*+]\s+[A-Z][^\n]{10,120}){3,}",
  "any",
  "Three or more bullets of near-identical length and shape.",
  "Turn into prose, or vary the items so each says something different.",
  1.2, 0)

# ---- 13. anti-markers: things human scientific writing does ------------
# Negative priors: their presence argues for a human author.
M("human_citation", "human",
  r"(\b[A-Z][a-z]+ (?:et al\.?|and [A-Z][a-z]+)(?:,? \(?(?:19|20)\d\d\)?)?|"
  r"\[\d{1,3}(?:[,–-]\s?\d{1,3})*\]|\((?:19|20)\d\d(?:[a-z])?\)|"
  r"\(\s?(?:ref\.?|reviewed in)\b[^)]{0,30}\))",
  "any",
  "Specific citation.",
  "",
  -1.4, 0)

M("human_measurement", "human",
  r"\b\d+(?:\.\d+)?\s?(?:%|nm|µm|um|mm|cm|kDa|kda|kb|bp|nt|mM|µM|uM|nM|pM|"
  r"mg|µg|ug|ng|ml|µl|ul|min|h|hr|hrs|s|°C|x\s?g|rpm|fold|U/ml)\b",
  "any",
  "Concrete measurement with a unit.",
  "",
  -1.1, 0)

M("human_stats", "human",
  r"(\bp\s?[<=>]\s?0?\.\d+|\bn\s?=\s?\d+|\bSD\b|\bSEM\b|\br\s?=\s?0?\.\d+|"
  r"\b95%\s?CI\b|\bANOVA\b|\bt-test\b|\bR²\b|\bFDR\b)",
  "any",
  "Statistic reported with its value.",
  "",
  -1.3, 0)

M("human_methods_detail", "human",
  r"\b(data not shown|as described (?:previously|in)|see (?:Methods|Fig|Table|Supplementary)|"
  r"in-house|kindly provided by|purchased from|Sigma|Thermo|Invitrogen|Qiagen|"
  r"catalog(?:ue)? no|lot no|overnight at|incubated (?:at|for)|washed (?:three|twice)|"
  r"according to the manufacturer)\b",
  "any",
  "Bench detail that only someone who did the work writes.",
  "",
  -1.6, 0)

M("human_gene_notation", "human",
  r"\b([A-Z]{2,6}\d{1,3}[A-Z]?\b|[A-Z][a-z]{2,5}\d{1,2}\b|"
  r"(?:anti|p|pro)-[A-Z][A-Za-z0-9]{1,8}\b|\b[A-Z]\d{2,4}[A-Z]\b)",
  "any",
  "Gene, protein or mutation notation.",
  "",
  -0.5, 0)

M("human_first_person_lab", "human",
  r"\b(we (?:found|observed|measured|tested|cloned|transfected|treated|stained|"
  r"sequenced|repeated|could not|failed to|were unable|decided|chose|reasoned|"
  r"hypothesi[sz]ed|next|then)|our (?:data|results|hands|experiments|lab))\b",
  "any",
  "First-person lab narrative in the past tense.",
  "",
  -0.9, 0)

M("human_hedge_specific", "human",
  r"\b(we cannot (?:exclude|rule out)|remains? (?:to be determined|unclear|unknown)|"
  r"this (?:interpretation|assay) (?:is|has) (?:limited|limitation)|"
  r"a caveat|the (?:main|chief) limitation|we did not (?:test|measure|address))\b",
  "any",
  "Specific, owned limitation.",
  "",
  -1.2, 0)


# ---- 14. lexical tells, named individually in the report ---------------
MARKERS.append({
    "id": "lex_hot_word",
    "group": "lexicon",
    "pattern": re.compile(
        r"\b(" + "|".join(sorted((re.escape(w) for w in HOT_WORDS), key=len, reverse=True)) + r")\b",
        re.I),
    "affinity": "any",
    "why": "Word from the measured LLM excess-vocabulary list (Kobak et al. 2025; Juzek and Ward 2025).",
    "fix": "Replace with the plain word you would use at the bench.",
    "prior": 1.3,
})

MARKERS.append({
    "id": "lex_kobak_word",
    "group": "lexicon",
    "pattern": re.compile(
        r"\b(" + "|".join(sorted((re.escape(w) for w in KOBAK_STYLE), key=len, reverse=True)) + r")\b",
        re.I) if KOBAK_STYLE else re.compile(r"(?!x)x"),
    "affinity": "any",
    "why": "Style word that rose sharply in PubMed abstracts after 2022 (Kobak et al. 2025).",
    "fix": "Use a plainer verb or adjective.",
    "prior": 0.4,
})


# --------------------------------------------------------------------------
def marker_by_id():
    return {m["id"]: m for m in MARKERS}


GROUPS = sorted({m["group"] for m in MARKERS})

if __name__ == "__main__":
    print("{} markers in {} groups".format(len(MARKERS), len(GROUPS)))
    print("groups: " + ", ".join(GROUPS))
    print("Kobak style words in use: {}".format(len(KOBAK_STYLE)))
    print("hot words: {}".format(len(HOT_WORDS)))
