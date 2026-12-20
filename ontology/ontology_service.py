from .domain_ontology import HR_ONTOLOGY, HR_TERMS

class HROntologyService:
    def describe_concept(self, concept_name: str):
        return HR_ONTOLOGY.get(concept_name)

    def get_relationships(self, concept_name: str):
        concept = self.describe_concept(concept_name)
        return concept.get("relationships", {}) if concept else {}

    def list_concepts(self):
        return list(HR_ONTOLOGY.keys())

    def normalize_term(self, term: str):
        return HR_TERMS.get((term or "").strip().lower())

    def get_ontology(self):
        return HR_ONTOLOGY
