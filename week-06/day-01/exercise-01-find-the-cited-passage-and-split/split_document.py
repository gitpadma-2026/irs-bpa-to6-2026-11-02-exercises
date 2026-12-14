"""The given split function, and what cell 3 of the notebook shows. You do not need to read this file.

A document here is Markdown text. Its blocks are the pieces between blank lines. A block that starts
with "## " is a section heading. A block that starts with "# " is the title, which is not a section.
Blocks before the first section heading are not passages. Every other block is a paragraph.
"""
import re


def blocks(document: str) -> list[tuple[str, str]]:
    """Return each block of the document with its kind, in order.

    Args:
        document: the document's text.

    Returns:
        One (kind, text) pair for each block. The kind is "Title, not a section", "Note, not a passage",
        "Section heading" or "Paragraph".
    """
    out = []
    seen_heading = False
    for block in document.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("## "):
            seen_heading = True
            out.append(("Section heading", block[3:].strip()))
        elif block.startswith("# "):
            out.append(("Title, not a section", block[2:].strip()))
        elif not seen_heading:
            out.append(("Note, not a passage", block))
        else:
            out.append(("Paragraph", block))
    return out


def split(document: str, rule: str, name: str, access_label: str) -> list[dict[str, str]]:
    """Split a document into passages that keep its name, their section and its access label.

    Args:
        document: the document's text.
        rule: "sections" (one passage for each section) or "paragraphs" (one passage for each paragraph).
        name: the document's name.
        access_label: the document's access label.

    Returns:
        The passages in order, each with passage_id, document, section, text and access_label.

    Raises:
        ValueError: the rule is not "sections" or "paragraphs".
    """
    if rule not in ("sections", "paragraphs"):
        raise ValueError('Set rule to "sections" or "paragraphs".')
    pieces: list[tuple[str, str]] = []  # (section, text) pairs, in the document's order
    section = ""
    for kind, text in blocks(document):
        if kind == "Section heading":
            section = text
            if rule == "sections":
                pieces.append((section, ""))
        elif kind == "Paragraph":
            if rule == "sections":
                pieces[-1] = (section, (pieces[-1][1] + "\n\n" + text).strip())
            else:
                pieces.append((section, text))
    prefix = name.lower().replace(" ", "-")
    return [{"passage_id": f"{prefix}-{n:02d}", "document": name, "section": section_name, "text": text,
             "access_label": access_label} for n, (section_name, text) in enumerate(pieces, 1)]


def full_schema(schema: str) -> str:
    """Return the learner's schema with its catalog: learner_07 and course.learner_07 both give course.learner_07.

    Exercise 2 asks for the schema without its catalog, so a learner may type it either way here.
    """
    name = str(schema).strip().strip("'\"`").strip()
    return name if name.lower().startswith("course.") else "course." + name


def save(schema: str, passages: list[dict[str, str]]) -> str:
    """Save the course's passages and these passages as the table passages in the schema.

    The table gets its change data feed, so that an index built from it follows its changes.

    Args:
        schema: the learner's schema, such as course.learner_07 (learner_07 is read the same way).
        passages: the passages that split() made.

    Returns:
        The line that cell 5 prints: the table's name, its rows, and how many are the learner's.
    """
    schema = full_schema(schema)
    if not re.fullmatch(r"course\.learner_\w+", schema, re.IGNORECASE) or schema.lower().endswith("_nn"):
        return "Your schema must be your own learner_NN, such as learner_07. Type it, then run this cell again."
    from pyspark.sql import SparkSession

    spark = SparkSession.getActiveSession()
    table = f"{schema}.passages"
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    # only public passages: later in the week the course table also holds restricted ones
    course = spark.table("course.procedures.passages").where("access_label = 'public'")
    mine = spark.createDataFrame(passages, "passage_id string, document string, section string, text string, "
                                           "access_label string")
    course.unionByName(mine, allowMissingColumns=True).write.mode("overwrite").option(
        "overwriteSchema", "true").saveAsTable(table)
    spark.sql(f"ALTER TABLE {table} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")
    return f"Saved {table}: {spark.table(table).count()} rows, {mine.count()} of them yours."


def split_and_show(document: str, rule: str, predicted: object) -> list[dict[str, str]]:
    """Split the IRS audits page by the learner's rule, print what cell 4 shows, and return the passages.

    Args:
        document: the page's text.
        rule: the rule typed in cell 4: "sections" or "paragraphs".
        predicted: the number of passages the learner predicted.

    Returns:
        The passages, or an empty list when the rule is not one of the two or the prediction is not a number
        (None, or a number in quotes, which the check does not accept either).
    """
    rule = str(rule).strip().lower()
    if rule not in ("sections", "paragraphs"):
        print('Type "sections" or "paragraphs" between the quotes of rule. Then run this cell again.')
        return []
    if predicted is None:
        print("Type your prediction in place of None, as a number with no quotes, such as 5. Then run this cell again.")
        return []
    if isinstance(predicted, bool) or not isinstance(predicted, int):  # the check reads only a number
        print("Type your prediction as a number, with no quotes, such as 5. Then run this cell again.")
        return []
    passages = split(document, rule, "IRS audits page", "public")
    print(f"Your rule made {len(passages)} passages. You predicted {predicted}.")
    for n, p in enumerate(passages, 1):
        print(f"{n}. {p['section']} ({len(p['text'].split())} words)")
    return passages


def show_blocks(document: str, words: int = 7) -> None:
    """Print what cell 3 shows: each block's kind, then a heading whole or a block's first words.

    Args:
        document: the page's text.
        words: how many words of a block that is not a heading to show.
    """
    for kind, text in blocks(document):
        shown = text if kind in ("Section heading", "Title, not a section") else " ".join(text.split()[:words]) + " ..."
        print(f"{kind}: {shown}")

