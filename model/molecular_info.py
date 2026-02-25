"""
Molecular Structure Module
Provides molecular formula and basic chemistry information for drugs
"""

from typing import Dict, Optional, Tuple


# Molecular data for common drugs (SMILES strings and formulas)
MOLECULAR_DATA = {
    "Metformin": {
        "smiles": "CN(C)C(=N)NC(=N)N",
        "formula": "C₄H₁₁N₅",
        "mw": "129.16 g/mol",
        "iupac": "3-(diaminomethylidene)-1,1-dimethylguanidine",
        "class": "Biguanide",
        "mechanism": "Decreases hepatic glucose production, increases insulin sensitivity"
    },
    "Aspirin": {
        "smiles": "CC(=O)Oc1ccccc1C(=O)O",
        "formula": "C₉H₈O₄",
        "mw": "180.16 g/mol",
        "iupac": "2-acetoxybenzoic acid",
        "class": "NSAID (Salicylate)",
        "mechanism": "Irreversibly inhibits COX-1 and COX-2 enzymes"
    },
    "Ibuprofen": {
        "smiles": "CC(C)Cc1ccc(cc1)C(C)C(=O)O",
        "formula": "C₁₃H₁₈O₂",
        "mw": "206.28 g/mol",
        "iupac": "2-(4-isobutylphenyl)propionic acid",
        "class": "NSAID (Propionic acid derivative)",
        "mechanism": "Non-selective COX inhibitor"
    },
    "Sildenafil": {
        "smiles": "CCCC1=NN(C2=C1N=C(NC2=O)C3=C(C=CC(=C3)S(=O)(=O)N4CCN(CC4)C)OCC)C",
        "formula": "C₂₂H₃₀N₆O₄S",
        "mw": "474.58 g/mol",
        "iupac": "1-[4-ethoxy-3-(6,7-dihydro-1-methyl-7-oxo-3-propyl-1H-pyrazolo[4,3-d]pyrimidin-5-yl)phenylsulfonyl]-4-methylpiperazine",
        "class": "PDE5 inhibitor",
        "mechanism": "Selective inhibition of phosphodiesterase type 5"
    },
    "Warfarin": {
        "smiles": "CC(=O)CC(C1=CC=CC=C1)C2=C(C3=CC=CC=C3OC2=O)O",
        "formula": "C₁₉H₁₆O₄",
        "mw": "308.33 g/mol",
        "iupac": "4-hydroxy-3-(3-oxo-1-phenylbutyl)chromen-2-one",
        "class": "Vitamin K antagonist",
        "mechanism": "Inhibits vitamin K epoxide reductase"
    },
    "Atorvastatin": {
        "smiles": "CC(C)c1c(C(=O)Nc2ccccc2)c(c(c(c1)c3ccccc3)c4ccc(cc4)F)C(=O)O",
        "formula": "C₃₃H₃₅FN₂O₅",
        "mw": "558.64 g/mol",
        "iupac": "[R-(R*,R*)]-2-(4-fluorophenyl)-β,δ-dihydroxy-5-(1-methylethyl)-3-phenyl-4-[(phenylamino)carbonyl]-1H-pyrrole-1-heptanoic acid",
        "class": "Statin (HMG-CoA reductase inhibitor)",
        "mechanism": "Competitively inhibits HMG-CoA reductase"
    },
    "Insulin": {
        "smiles": "N/A (complex protein)",
        "formula": "C₂₅₇H₃₈₃N₆₅O₇₇S₆",
        "mw": "5808 Da",
        "iupac": "Insulin (polypeptide hormone)",
        "class": "Peptide hormone",
        "mechanism": "Binds insulin receptor, promotes glucose uptake"
    },
    "Lisinopril": {
        "smiles": "NCCCC[C@H](N[C@@H](CCc1ccccc1)C(=O)O)C(=O)N2CCC[C@H]2C(=O)O",
        "formula": "C₂₁H₃₁N₃O₅",
        "mw": "405.49 g/mol",
        "iupac": "(S)-1-[N²-(1-carboxy-3-phenylpropyl)-L-lysyl]-L-proline",
        "class": "ACE inhibitor",
        "mechanism": "Inhibits angiotensin-converting enzyme"
    },
    "Levothyroxine": {
        "smiles": "NC(Cc1cc(I)c(Oc2cc(I)c(O)c(I)c2)c(I)c1)C(=O)O",
        "formula": "C₁₅H₁₁I₄NO₄",
        "mw": "776.87 g/mol",
        "iupac": "O-(4-hydroxy-3,5-diiodophenyl)-3,5-diiodo-L-tyrosine",
        "class": "Thyroid hormone",
        "mechanism": "Replacement therapy for hypothyroidism"
    },
    "Thalidomide": {
        "smiles": "O=C1CCC(N1)C(=O)N2C(C(=O)NC2=O)c3ccccc3",
        "formula": "C₁₃H₁₀N₂O₄",
        "mw": "258.23 g/mol",
        "iupac": "2-(2,6-dioxopiperidin-3-yl)-1H-isoindole-1,3(2H)-dione",
        "class": "Immunomodulatory agent",
        "mechanism": "TNF-α inhibitor, anti-angiogenic"
    },
    "Adrenaline": {
        "smiles": "CNC[C@H](C1=CC(=C(C=C1)O)O)O",
        "formula": "C₉H₁₃NO₃",
        "mw": "183.20 g/mol",
        "iupac": "4-[(1R)-1-hydroxy-2-(methylamino)ethyl]benzene-1,2-diol",
        "class": "Catecholamine",
        "mechanism": "Stimulates alpha- and beta-adrenergic receptors"
    },
    "Epinephrine": {
        "smiles": "CNC[C@H](C1=CC(=C(C=C1)O)O)O",
        "formula": "C₉H₁₃NO₃",
        "mw": "183.20 g/mol",
        "iupac": "4-[(1R)-1-hydroxy-2-(methylamino)ethyl]benzene-1,2-diol",
        "class": "Catecholamine",
        "mechanism": "Stimulates alpha- and beta-adrenergic receptors"
    }
}


def get_molecular_info(drug_name: str) -> Tuple[Optional[Dict], Optional[str]]:
    """
    Get molecular information for a drug.
    
    Args:
        drug_name: Name of the drug
    
    Returns:
        Tuple of (molecular_data_dict, error_message)
    """
    try:
        # Fuzzy matching
        drug_name_lower = drug_name.lower().strip()
        
        for db_drug, data in MOLECULAR_DATA.items():
            if db_drug.lower() in drug_name_lower or drug_name_lower in db_drug.lower():
                return data, None
        
        return None, f"Detailed molecular data not yet available for '{drug_name}'"
        
    except Exception as e:
        return None, f"Error fetching molecular data: {str(e)}"


def format_molecular_info(drug_name: str) -> str:
    """Format molecular info as markdown."""
    data, error = get_molecular_info(drug_name)
    
    if error:
        return f"ℹ️ Molecular data is being expanded. Currently available for select drugs."
    
    output = f"### 🧪 Molecular Information: {drug_name}\n\n"
    output += f"**Chemical Formula:** {data['formula']}\n\n"
    output += f"**Molecular Weight:** {data['mw']}\n\n"
    output += f"**Drug Class:** {data['class']}\n\n"
    output += f"**Mechanism of Action:** {data['mechanism']}\n\n"
    
    if data['smiles'] != "N/A (complex protein)":
        output += f"**SMILES:** `{data['smiles']}`\n\n"
    
    output += f"**IUPAC Name:** {data['iupac']}\n"
    
    return output


# ========== TESTING ==========

if __name__ == "__main__":
    print("=== Molecular Data Test ===\n")
    
    test_drugs = ["Metformin", "Aspirin", "Unknown"]
    
    for drug in test_drugs:
        print(f"\n{drug}:")
        print("-" * 50)
        data, error = get_molecular_info(drug)
        
        if error:
            print(f"Error: {error}")
        else:
            print(f"Formula: {data['formula']}")
            print(f"MW: {data['mw']}")
            print(f"Class: {data['class']}")
