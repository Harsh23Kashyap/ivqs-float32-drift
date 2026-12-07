// Loads public/data.json, which build/project_data.py writes from validated results only.
export type Arm = "A" | "B" | "C" | "D";

export interface Condition {
  id: string;
  box: [number, number];
  steps: number;
  primary: boolean;
  median_C_over_A: number;
  ci95_C_over_A: [number, number];
  median_B_over_A: number;
  ci95_B_over_A: [number, number];
  pairs_C_below_A: number;
  errors: Record<Arm, number[]>;
}

export interface Claim { id: string; text: string; display_values: string[]; label: string; evidence: string[] }

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  cohort: { pairs: number; vertices: number; eval_seed: number };
  conditions: Condition[];
  example_pair: number;
  inputs: Record<string, string>;
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.conditions)) throw new Error("unexpected data shape");
  const pairs = data.cohort?.pairs;
  if (data.conditions.length !== 6 || !data.conditions.every((c) => (["A", "B", "C", "D"] as Arm[]).every((a) => c.errors?.[a]?.length === pairs))) {
    throw new Error("unexpected condition count or pair count");
  }
  return data;
}
