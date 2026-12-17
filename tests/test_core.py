import core


def test_skills_whole_words():
    assert core.find_skills("Python, SQL and JavaScript") == ["python", "sql", "javascript"]


def test_job_match():
    result = core.match_job("Python developer", "Need Python and SQL")
    assert result["matched"] == ["python"] and result["missing"] == ["sql"]


def test_questions():
    resume = "TECHNICAL SKILLS\nProgramming: Python, SQL\nPROJECTS\nFraud Detection | Python"
    assert "Python, SQL" in core.ask("Which programming languages?", resume, "", "Data Analyst")[0]
    assert "excel" in core.ask("What should I improve?", resume, "", "Data Analyst")[0]
    assert "could not find" in core.ask("favourite holiday", resume, "", "Data Analyst")[0]
