import sys
from pypdf import PdfReader
from chunker import chunk_pages
from search import index, search

PDF = sys.argv[1] if len(sys.argv) > 1 else "real.pdf"

# (question, page of the PDF that has the answer)
TESTS = [
    # --- exact-term questions (keywords appear on the page) ---
    ("How popular is Wikipedia among websites, and when did it start?", 6),
    ("How many entries had the authors posted on their blog by the time the book was printed?", 7),
    ("Which prize did Jimmy Wales receive in 2011?", 9),
    ("Which anti-drug organization has its headquarters in Inglewood?", 15),
    ("Which Danish king is mentioned in the Number the Stars entry?", 23),
    ("Which Keebler elf promoted Munch-ems?", 24),
    ("Who co-wrote the Rebecca Black song Friday?", 27),
    ("How much prize money is up for grabs in Wacky Races?", 29),
    ("On what date was Azaria Chamberlain taken by a dingo?", 39),
    ("Which creature is on the TMNT III box art but missing from the game?", 47),
    # --- paraphrased questions (different words than the page) ---
    ("What strange digestive side effect did a children's monster cereal cause?", 12),
    ("What is the height of the actor who wears a wig?", 16),
    ("How was the robotic movie monster's metal opponent defeated?", 19),
    ("Who was nearly cast as the robot assassin in James Cameron's film?", 20),
    ("Is it easy to get into the Pennsylvania campus that feels like high school?", 22),
    ("Why did jokes about the cartoon knight's face stop working?", 28),
    ("Where does the famous weather-predicting groundhog stay outside of February?", 44),
    ("Which cartoon character throws a fish that comes back like a boomerang?", 45),
    ("In what ways is the Sesame Street counter unlike a typical bloodsucker?", 18),
    ("Which genre of music is said to be the ancestor of skiffle?", 13),
]

reader = PdfReader(PDF)
pages = [{"page": n, "text": p.extract_text() or ""}
         for n, p in enumerate(reader.pages, 1)]
index(chunk_pages(pages), persist=False)

modes = sys.argv[2:] or ["vector", "bm25", "hybrid"]
for mode in modes:
    hits = 0
    print(f"\n=== {mode} ===")
    for question, page in TESTS:
        found = [c["page"] for c in search(question, mode=mode)]
        ok = page in found
        hits += ok
        if not ok:
            print("FAIL", question, "expected", page, "got", found)
    print(f"{mode}: {hits}/{len(TESTS)}")