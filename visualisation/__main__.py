import argparse
from pathlib import Path

from parsimonious.exceptions import ParseError, VisitationError

from grammar_parser import Gentufa
from visitor import GentufaVisitor
from . import render_html


def main():
    parser = argparse.ArgumentParser(description="Visualise Lojban sentences offline.")
    parser.add_argument("text", help="Lojban text, quoted as a single argument")
    parser.add_argument("-o", "--output", type=Path, required=True, help="New HTML file")
    args = parser.parse_args()
    try:
        tree = Gentufa().get_parsed_text(args.text.strip())
        page = render_html(GentufaVisitor(tree).get_output())
        with args.output.open("x", encoding="utf-8") as file:
            file.write(page)
    except (ParseError, VisitationError, ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
