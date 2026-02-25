import xml.etree.ElementTree as ET
import csv
import os
import sys

# Increase CSV field size limit just in case
csv.field_size_limit(sys.maxsize)

def parse_drugbank_xml(xml_file, output_file, existing_diseases_file=None):
    """
    Parses DrugBank XML to extract:
    1. Drug-Drug Interactions (structured)
    2. Drug-Disease Indications (text mining against existing vocabulary)
    3. Drug-Target Interactions (structured)
    """
    
    print(f"Parsing {xml_file}...")
    
    # Load existing diseases vocabulary if provided
    known_diseases = set()
    if existing_diseases_file and os.path.exists(existing_diseases_file):
        print(f"Loading disease vocabulary from {existing_diseases_file}...")
        try:
            with open(existing_diseases_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f, delimiter='\t')
                for row in reader:
                    if len(row) >= 3:
                        # row[2] is the disease name in the triples file
                        known_diseases.add(row[2].lower())
        except Exception as e:
            print(f"Warning: Could not load existing diseases: {e}")
            
    print(f"Loaded {len(known_diseases)} known diseases for text mining.")

    # Namespace map
    ns = {'db': 'http://www.drugbank.ca'}
    
    triples = []
    
    context = ET.iterparse(xml_file, events=('end',))
    
    drug_count = 0
    interaction_count = 0
    indication_count = 0
    target_count = 0
    
    for event, elem in context:
        if elem.tag == '{http://www.drugbank.ca}drug':
            drug_name_elem = elem.find('db:name', ns)
            drug_id_elem = elem.find('db:drugbank-id[@primary="true"]', ns)
            
            if drug_name_elem is not None and drug_id_elem is not None:
                drug_name = drug_name_elem.text
                drug_id = drug_id_elem.text
                
                # 1. Extract Drug-Drug Interactions
                for interaction in elem.findall('db:drug-interactions/db:drug-interaction', ns):
                    interact_drug_name = interaction.find('db:name', ns)
                    if interact_drug_name is not None:
                        triples.append((drug_name, 'interacts_with', interact_drug_name.text))
                        interaction_count += 1

                # 2. Extract Indications (Text Mining)
                indication_elem = elem.find('db:indication', ns)
                if indication_elem is not None and indication_elem.text:
                    indication_text = indication_elem.text.lower()
                    for disease in known_diseases:
                        if disease in indication_text:
                            triples.append((drug_name, 'treats', disease.title())) # Restore title case roughly
                            indication_count += 1
                            
                # 3. Extract Targets
                for target in elem.findall('db:targets/db:target', ns):
                     target_name_elem = target.find('db:name', ns)
                     if target_name_elem is not None:
                         triples.append((drug_name, 'targets', target_name_elem.text))
                         target_count += 1

                drug_count += 1
                if drug_count % 100 == 0:
                    print(f"Processed {drug_count} drugs...", end='\r')
            
            # Clear element to save memory
            elem.clear()
            
    print(f"\nFinished parsing.")
    print(f"Total Drugs: {drug_count}")
    print(f"Extracted Drug-Drug Interactions: {interaction_count}")
    print(f"Extracted Drug-Disease Indications: {indication_count}")
    print(f"Extracted Drug-Target Interactions: {target_count}")
    
    # Write to output file
    print(f"Writing triples to {output_file}...")
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter='\t')
        for triple in triples:
            writer.writerow(triple)
            
    print("Done!")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    xml_path = os.path.join(base_dir, 'full database.xml')
    output_path = os.path.join(base_dir, 'data', 'drug_bank_triples.tsv')
    existing_triples_path = os.path.join(base_dir, 'data', 'drug_disease_triples.tsv')
    
    if not os.path.exists(xml_path):
        print(f"Error: XML file not found at {xml_path}")
        # Build path manually if needed
        xml_path = r"c:\Users\shoai\OneDrive\Desktop\FUZAIL PROJECT\full database.xml"
        
    parse_drugbank_xml(xml_path, output_path, existing_triples_path)
