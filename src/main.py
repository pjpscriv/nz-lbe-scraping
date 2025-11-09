import os
from parser import ENZParser
from providers.electionz import Electionz


def save_pdf_text(name: str, provider: str, text: str):
    # Create provider directory in ./output if it doesn't exist
    os.makedirs("output", exist_ok=True)
    os.makedirs(os.path.join("output", provider), exist_ok=True)

    # Save the PDF text to a file
    filename = f"{name.lower().replace(' ', '_')}.txt"
    with open(os.path.join("output", provider, filename), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Saved PDF text to {filename}")


def download_save_electionz_pdfs():
    # Initialise
    electionz = Electionz()
    
    # Get links
    links = electionz.get_links()

    # Log
    print("Got Local Links:")
    for link in links.local_links:
        print(f" - {link.name}: {link.link}")
    print()
    print("Got Regional Links:")
    for link in links.regional_links:
        print(f" - {link.name}: {link.link}")
    print()

    # Get + save PDF text
    for local in links.local_links:
        pdf_text = electionz.get_pdf_text(local.link)
        print(f"{local.name} PDF text (first 100 chars):\n{pdf_text[:100]}...\n")
        # Save PDF text
        save_pdf_text(local.name, "electionz", pdf_text)

    for regional in links.regional_links:
        pdf_text = electionz.get_pdf_text(regional.link)
        print(f"{regional.name} PDF text (first 100 chars):\n{pdf_text[:100]}...\n")
        # Save PDF text
        save_pdf_text(regional.name, "electionz", pdf_text)


def get_output_file_paths(provider: str):
    provider_dir = os.path.join("output", provider)
    if not os.path.exists(provider_dir):
        print(f"No output directory found for provider '{provider}'.")
        return []

    file_paths = []
    for root, _, files in os.walk(provider_dir):
        for file in files:
            if file.endswith(".txt"):
                file_paths.append(os.path.join(root, file))
    return file_paths


if __name__ == "__main__":
    # download_save_electionz_pdfs()
    file_paths = get_output_file_paths("electionz")

    # Get Wellington City Council as an example
    welly_index = -6
    wellington_path = file_paths[welly_index]
    with open(wellington_path, "r", encoding="utf-8") as f:
        ashburton_text = f.readlines()
    
    parser = ENZParser(ashburton_text)
    parsed_data = parser.int_data

    sections = parser._parse_sections()

    print("\n\n------------------- Parsed Data -------------------")
    print(f"Title: {parsed_data['title']}")
    print(f"Sections: {len(parsed_data['sections'])} sections")

    for i, p_sect in enumerate(sections):
        print(f"\n\x1b[38;5;208;47;1m Parsed Section {i+1} \x1b[0m")
        print(f" Title: {p_sect['title']}")
        print(f" Contested: {p_sect['contested']}")
        print(f" Vacancies: {p_sect['vacancies']}")
        print()
