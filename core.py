import io, os, re
import requests
from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = ["python", "sql", "java", "c++", "html", "css", "javascript", "excel", "power bi", "tableau",
          "pandas", "numpy", "scikit-learn", "machine learning", "deep learning", "nlp", "statistics",
          "data visualization", "eda", "tensorflow", "streamlit", "fastapi", "flask", "rest api",
          "docker", "kafka", "git", "linux", "aws", "mysql", "oracle", "networking"]


def read_resume(name, data):
    """Return the text of a PDF, DOCX or TXT file."""
    name = name.lower()
    if name.endswith(".pdf"):
        text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    elif name.endswith(".docx"):
        text = "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    else:
        text = data.decode("utf-8", errors="ignore")
    if not text.strip():
        raise ValueError("No text found. Scanned image files are not supported.")
    return text


def clean(text):
    text = re.sub(r"\S+@\S+|http\S+", " ", text.lower())
    return " ".join(re.sub(r"[^a-z+# ]", " ", text).split())


def find_skills(text):
    text = text.lower()
    return [s for s in SKILLS if re.search(rf"(?<![a-z]){re.escape(s)}(?![a-z])", text)]


def ats_checks(text):
    low = text.lower()
    return {"Email": bool(re.search(r"\S+@\S+\.\w+", text)),
            "Phone number": bool(re.search(r"\d[\d\s-]{8,}\d", text)),
            "Skills section": "skills" in low,
            "Projects section": "project" in low,
            "Education section": "education" in low,
            "Numbers in achievements": bool(re.search(r"\d+\s?%|\d,\d{3}", text)),
            "Length of 250 to 900 words": 250 <= len(text.split()) <= 900}


def match_job(resume, job):
    """TF-IDF similarity plus the skills the job asks for."""
    vectors = TfidfVectorizer(stop_words="english").fit_transform([clean(resume), clean(job)])
    wanted, have = find_skills(job), find_skills(resume)
    return {"similarity": float(cosine_similarity(vectors[0], vectors[1])[0, 0]),
            "matched": [s for s in wanted if s in have],
            "missing": [s for s in wanted if s not in have]}


HEADINGS = ["professional summary", "summary", "technical skills", "skills", "work experience",
            "experience", "projects", "education", "certifications"]
ROLES = {
    "Data Analyst": ["sql", "excel", "power bi", "tableau", "python", "pandas", "statistics", "data visualization"],
    "Data Scientist": ["python", "sql", "statistics", "machine learning", "pandas", "deep learning", "nlp", "aws"],
    "ML Engineer": ["python", "machine learning", "scikit-learn", "tensorflow", "docker", "fastapi", "git", "aws"],
}


def make_chunks(text, source="Resume", size=4):
    """Chunk by resume section. Each "Label: items" line becomes its own chunk."""
    blocks, section, block = [], "Header", []
    for line in (x.strip() for x in text.splitlines()):
        if not line:
            continue
        heading = line.lower().rstrip(":") in HEADINGS
        label = section.endswith("skills") and re.match(r"[A-Z][\w &]+:", line)
        wrapped = block and not heading and not label and (line[0].islower() or block[-1].endswith(","))
        if wrapped:
            block[-1] += " " + line
            continue
        if block and (heading or label or (len(block) >= size and section != "projects") or (section == "projects" and "|" in line)):
            blocks.append((section, block))
            block = []
        if heading:
            section = line.lower().rstrip(":")
        else:
            block.append(line)
    if block:
        blocks.append((section, block))
    return [{"source": f"{source}: {name}", "section": name, "text": "\n".join(lines)}
            for name, lines in blocks]


def simplify(text):
    """Lower case and trim endings, so 'internships' matches 'intern'."""
    return re.sub(r"(?<=\w{3})(ships?|s)\b", "", text.lower())


def retrieve(question, chunks, top_k=4, min_score=0.08):
    """Vector search: TF-IDF embeddings compared with cosine similarity."""
    if not question.strip() or not chunks:
        return []
    vectorizer = TfidfVectorizer(stop_words=[x for w in ENGLISH_STOP_WORDS for x in (simplify(w), simplify(simplify(w)))],
                                 ngram_range=(1, 2), sublinear_tf=True, preprocessor=simplify)
    store = vectorizer.fit_transform([f"{c['section']}\n{c['text']}" for c in chunks])
    scores = cosine_similarity(vectorizer.transform([question]), store)[0]
    best = scores.argsort()[::-1][:top_k]
    return [{**chunks[i], "score": float(scores[i])} for i in best if scores[i] >= min_score]


def bullets(lines):
    return "\n".join(f"- {line.lstrip('• ')}" for line in lines)


def direct_answer(question, chunks):
    """Answer common list questions from the matching resume section."""
    q = question.lower()

    def section(word):
        return [c for c in chunks if word in c["section"]]

    def lines(found):
        return [x for c in found for x in c["text"].splitlines()]

    for chunk in section("skills"):
        label, _, items = chunk["text"].partition(":")
        words = label.lower()
        if words in q or ("programming" in words and "language" in q):
            return f"**{label}:** {' '.join(items.split())}", [chunk]
    if re.search(r"\bprojects\b", q):
        found = section("projects")
        titles = [x for x in lines(found) if "|" in x]
    elif re.search(r"internships\b|experience", q):
        found = section("experience")
        titles = [x for x in lines(found) if "|" in x]
    elif re.search(r"certifi|education|degree|stud(y|ied)", q):
        found = section("certif" if "certifi" in q else "education")
        titles = lines(found)
    elif re.search(r"\bskills\b", q):
        found = section("skills")
        titles = lines(found)
    else:
        return None
    return (bullets(titles), found) if titles else None


STRICT = "Use only the context. If it does not contain the answer, say so."
ROLE_RULE = ("The context is the resume. Use general knowledge of what the target role needs, "
             "and do not claim the resume has anything it does not show.")


def ask_groq(question, context, rule=STRICT):
    prompt = ("You are a helpful career assistant. Answer the question directly in your own words. "
              f"{rule}\n\n"
              f"Context:\n{context}\n\nQuestion: {question}")
    reply = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}"}, timeout=30,
        json={"model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
              "messages": [{"role": "user", "content": prompt}]})
    reply.raise_for_status()
    return reply.json()["choices"][0]["message"]["content"]


def ask(question, resume, guide, role):
    """Return (answer, sources) for a question about the resume or career."""
    chunks = make_chunks(resume)
    tips = [{"source": "Career guide", "section": "guide", "text": x} for x in guide.splitlines() if x.strip()]
    if re.search(r"improve|learn|missing|lack|weak|gap|prepare", question.lower()):
        if role not in ROLES:
            if not os.getenv("GROQ_API_KEY"):
                return f"Typed roles need a Groq key. Offline roles: {', '.join(ROLES)}.", []
            sources = [c for c in chunks if c["section"] != "Header"]
            context = "\n".join(c["text"] for c in sources)
            try:
                return ask_groq(question, f"Target role: {role}\n\n{context}", ROLE_RULE), sources
            except (requests.RequestException, KeyError, ValueError) as error:
                return f"Groq request failed ({error}).", []
        missing = [s for s in ROLES[role] if s not in find_skills(resume)]
        sources = [t for t in tips if t["text"].split(":")[0].lower() in missing]
        advice = [t["text"] for t in sources] or [f"{s}: build a small project that uses it." for s in missing]
        reply = (f"For a {role} role, your resume does not mention: **{', '.join(missing)}**.\n\n"
                 + bullets(advice)) if missing else f"Your resume lists all the core {role} skills checked here."
        sources += [c for c in chunks if "skills" in c["section"]]
    else:
        direct = direct_answer(question, chunks)
        if direct:
            reply, sources = direct
        else:
            sources = retrieve(question, chunks + tips)
            if not sources:
                return "I could not find this in the documents.", []
            reply = "Closest match:\n\n" + bullets(sources[0]["text"].splitlines())
    if os.getenv("GROQ_API_KEY"):
        context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in sources)
        try:
            reply = ask_groq(question, f"Target role: {role}\nDraft facts: {reply}\n\n{context}")
        except (requests.RequestException, KeyError, ValueError) as error:
            reply = f"Groq request failed ({error}).\n\n{reply}"
    return reply, sources