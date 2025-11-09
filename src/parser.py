UNCONTESTED_PHRASE = "As the number of nominations received did not exceed the number of vacancies"

class ENZParser:
    logging: bool
    raw_data: str
    int_data: dict

    def __init__(self, raw_data: list[str], logging: bool = True):
        self.raw_data = raw_data
        self.logging = logging
        self.int_data = self._parse()

    def _is_index_of_section_start(self, index: int, lines: list[str]) -> bool:
        ''' An index is the start of a section if:
            - It starts with "Mayor" or
            - It, or the line after it, contain "vacancy" (e.g. "(1 vacancy)", "(2 vacancies)")
        '''
        if index < 3 or index + 2 > len(lines) or lines[index].strip() == "":
            return False
        if (lines[index].startswith("Mayor") or ("(1 vacancy)" in lines[index] or " vacancies)" in lines[index])) and lines[index - 1].strip() == "":
            return True
        if ("(1 vacancy)" in lines[index + 1] or " vacancies)" in lines[index + 1]):
            return True
        return False
    
    def _is_index_of_electoral_officer_block_start(self, index: int, lines: list[str]) -> bool:
        ''' An index is the start of an electoral officer block if:
            - The line after it is "Electoral Officer"
        '''
        if index + 1 < len(lines) and lines[index + 1].strip() == "Electoral Officer":
            return True
        return False

    def _log(self, message: str, end: str = "\n"):
        if self.logging:
            print(message, end=end)

    def _parse(self) -> dict:
        lines = self.raw_data

        # We're going to use an index to track our position through the file
        i = 0

        # First non-empty line is the title
        self._log("Finding title...")
        while i < len(lines) and lines[i].strip() == "":
            i += 1
        title = lines[i].strip()
        i += 1
        
        # The blurb is everything from the title until the first section start line
        self._log("Finding blurb...")
        blurb_lines = []
        while i < len(lines) and not self._is_index_of_section_start(i, lines):
            blurb_lines.append(lines[i].strip())
            i += 1

        # Now we parse sections - until electoral officer block
        self._log("Finding sections...")
        sections: list[dict] = []
        while i < len(lines):
            self._log(f" Finding section {len(sections) + 1}...", end="")
            s_lines = [ lines[i].strip() ]
            i += 1
            while i < len(lines) and not self._is_index_of_section_start(i, lines) and not self._is_index_of_electoral_officer_block_start(i, lines):
                s_lines.append(lines[i].strip())
                i += 1
            sections.append({ "lines": s_lines })
            self._log(f"  ...found {len(s_lines)} lines")

            if self._is_index_of_electoral_officer_block_start(i, lines):
                break
        
        # The electoral officer block is everything until the next empty line
        self._log("Finding electoral officer block...")
        electoral_officer_lines = []
        while i < len(lines) and lines[i].strip() != "":
            electoral_officer_lines.append(lines[i].strip())
            i += 1
        
        # The endmatter is everything after the electoral officer block until the end of the file
        self._log("Finding endmatter...")
        endmatter_lines = []
        while i < len(lines):
            endmatter_lines.append(lines[i].strip())
            i += 1
        
        # Return the parsed data
        return {
            "title": title,
            "blurb": blurb_lines,
            "sections": sections,
            "electoral_officer_block": "\n".join(electoral_officer_lines).strip(),
            "endmatter": "\n".join(endmatter_lines).strip()
        }
    
    def _parse_sections(self) -> list[dict]:
        if not self.int_data:
            self.int_data = self._parse()
        sections = self.int_data.get("sections", {})
        parsed_sections = [self._parse_section(s.get("lines", [])) for s in sections]
        return parsed_sections

    def _parse_section(self, section: list[str]) -> dict:
        # First parse the "first line", it can be one or two lines
        first_line = section[0]
        if section[1].strip() != "":
            first_line += " " + section[1].strip()
        
        # Remove "Votes Received" if it's there
        if first_line.endswith("Votes Received"):
            first_line = first_line[:-len("Votes Received")].strip()
        
        # Now parse the title, contested, vacancies
        # If is a Mayoralty, there's 1 vacancy
        if first_line.startswith("Mayor"):
            title = first_line
            vacancies = 1
        
        # If it has "(1 vacancy)" parse that
        elif first_line.endswith("(1 vacancy)"):
            title = first_line[:-len("(1 vacancy)")].strip()
            vacancies = 1
        
        # If it has "(X vacancies)" parse that
        elif " vacancies)" in first_line:
            try:
                title = first_line.split("(")[0].strip()
                vacancies = int(first_line.split("(")[-1].split(" ")[0])
            except ValueError:
                title = first_line
                vacancies = 0
        
        # If none of these match, throw an error
        else:
            raise ValueError(f"Unrecognized section header: {first_line}")

        # Check if contested
        if UNCONTESTED_PHRASE in "\n".join(section):
            contested = False
        else:
            contested = True
        
        # TODO: Parse candidates, votes, etc.

        return {
            "title": title,
            "contested": contested,
            "vacancies": vacancies,
        }
