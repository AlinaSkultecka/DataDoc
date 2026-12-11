import type {
  LiteratureSource,
  SupportingPassage,
  ResearchResponse,
} from "@/api/research";

export const examplePassage: SupportingPassage = {
  source_id: "S1",

  chunk_id: "PMC123456_1",

  text: "Synthetic supporting evidence for automated tests.",

  source_type: "local_full_text",

  discovery_method: "local_retrieval",

  page: 0,

  page_label: "1",
};

export const exampleSource: LiteratureSource = {
  pmcid: "PMC123456",

  title: "Example scientific publication",

  authors: ["Example A", "Example B"],

  journal: "Example Journal",

  publication_date: "2025 Jan 1",

  doi: "10.0000/example",

  url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC123456/",

  source_types: ["local_full_text"],

  discovery_methods: ["local_retrieval"],

  citation_ids: ["S1"],

  supporting_passages: [examplePassage],
};

export const exampleResearch: ResearchResponse = {
  question: "Example research question?",

  answer: "Example research finding [S1].",

  evidence_sufficient: true,

  literature_sources: [exampleSource],

  warnings: [],

  research: {
    strategy: "semantic",

    retrieved_chunk_count: 1,

    external_search_performed: false,

    external_chunk_count: 0,

    web_search_performed: false,

    web_chunk_count: 0,
  },
};