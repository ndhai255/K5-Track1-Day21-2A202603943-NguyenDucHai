"""Chat Trợ lý (phiên riêng) sinh dataset đề xuất theo prompt ở docs/04-dataset.md.
Output thô lưu vào ngay-21/bang-chung/, chưa phải ground truth: phải soát tay rồi mới chép sang 2-dataset.csv.
Usage: python3 scripts/gen_dataset.py
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import llm

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = "claude-sonnet-5-5"

def main():
    task = (ROOT / "ngay-21/1-task.md").read_text(encoding="utf-8")
    sample = (ROOT / "du-lieu/bus-sample.csv").read_text(encoding="utf-8")
    msg = f"""Task Definition:

{task}

Sample cases (reuse these 6 as A01-A06 unchanged):
{sample}

Based on the Task Definition above and these sample cases:

Act as an Evaluation Dataset Designer. Help me create a high-quality evaluation dataset.

Step 1 - Brainstorm: list scenario categories: happy_path, variation, ambiguous, failure_prone,
out_of_scope, adversarial. For each, list 3-5 concrete situations a real user would cause.
Step 2 - Generate: write 24 realistic inputs in total, at least 3 per category. Make them diverse,
not paraphrases of each other. Write them the way real Vietnamese users text (some without diacritics,
abbreviations, typos).
Step 3 - Ground truth: for every input, give the expected output strictly according to the Task Definition.
Step 4 - Validate: check each expected output is unambiguous and follows the output schema.
Mark any case that needs an extra assumption with NEEDS_REVIEW in the rationale.

Return ONE CSV code block with header:
id,category,input,intent,from,to,date,time,seats,seat_type,missing,rationale
Quote every text field with double quotes. Do not invent facts not in the Task Definition."""
    raw = llm.ask("You are a helpful assistant.", msg, MODEL, timeout=900)
    (ROOT / "ngay-21/bang-chung/dataset-ai-de-xuat-raw.md").write_text(raw, encoding="utf-8")
    m = re.search(r"```(?:csv)?\n(id,category.*?)```", raw, re.S)
    if not m:
        sys.exit("không thấy khối CSV")
    (ROOT / "ngay-21/bang-chung/dataset-ai-de-xuat.csv").write_text(m.group(1), encoding="utf-8")
    print(m.group(1))

if __name__ == "__main__":
    main()
