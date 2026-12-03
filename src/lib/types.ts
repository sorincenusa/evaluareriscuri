export interface Company {
  id: string;
  name: string;
  caen_code?: string;
  cui?: string;
  reg_com?: string;
  address?: string;
  description?: string;
  created_by?: string;
  created_at: string;
  updated_at: string;
  workplaces?: Workplace[];
}

export interface Workplace {
  id: string;
  company_id: string;
  title: string;
  location?: string;
  workers_count: number;
  hours_per_day: number;
  sector?: string;
  code?: string;
  environment_description?: string;
  tasks_description?: string;
  equipment_description?: string;
  worker_description?: string;
  created_at: string;
  updated_at: string;
  company?: Company;
  risk_factors?: RiskFactor[];
}

export interface RiskComponent {
  id: string;
  name: string;
  description?: string;
  order: number;
}

export interface RiskType {
  id: string;
  component_id: string;
  name: string;
  description?: string;
}

export interface RiskFactor {
  id: string;
  workplace_id: string;
  component_id: string;
  risk_type_id: string;
  description: string;
  severity: number;
  probability: number;
  risk_value: number;
  order_index: number;
  component?: { name: string };
  risk_type?: { name: string };
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface Measure {
  id: string;
  risk_factor_id: string;
  measure_type_id: string;
  description: string;
  status: 'proposed' | 'implemented' | 'verified';
  responsible?: string;
  due_date?: string;
  created_at: string;
  updated_at: string;
}
