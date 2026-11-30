export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
}

export interface EmployeeMinimal {
  id: string;
  employee_number: string;
  full_name: string;
  job_title: string;
  profile_photo_url: string | null;
  employment_status: string;
}

export interface Employee {
  id: string;
  employee_number: string;
  user_id: string | null;
  first_name: string;
  last_name: string;
  middle_name: string | null;
  full_name: string;
  email: string;
  personal_email: string | null;
  phone: string | null;
  date_of_birth: string | null;
  gender: string | null;
  nationality: string | null;
  job_title: string;
  employment_type: string;
  employment_status: string;
  hire_date: string | null;
  probation_end_date: string | null;
  termination_date: string | null;
  department_id: string | null;
  department: Department | null;
  reporting_manager_id: string | null;
  reporting_manager: EmployeeMinimal | null;
  office_id: string | null;
  office: Office | null;
  profile_photo_url: string | null;
  bio: string | null;
  invited_at: string | null;
  submitted_at: string | null;
  approved_at: string | null;
  created_at: string | null;
  salary_amount?: number | null;
  salary_currency?: string;
  salary_frequency?: string;
  bank_name?: string | null;
  bank_account_number?: string | null;
}

export interface Department {
  id: string;
  name: string;
  code: string | null;
  description: string | null;
  parent_department_id: string | null;
  head_employee_id: string | null;
  head: EmployeeMinimal | null;
  cost_center: string | null;
  budget_amount: number | null;
  budget_currency: string | null;
  is_active: boolean;
  display_order: number;
  employee_count: number;
  created_at: string | null;
  children?: Department[];
}

export interface Office {
  id: string;
  name: string;
  office_type: string;
  country: string;
  city: string | null;
  address: string | null;
  postal_code: string | null;
  timezone: string | null;
  phone: string | null;
  email: string | null;
  manager_employee_id: string | null;
  manager: EmployeeMinimal | null;
  is_active: boolean;
  opened_date: string | null;
  employee_count: number;
  created_at: string | null;
}

export interface Platform {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  platform_type: string | null;
  status: string;
  logo_url: string | null;
  launch_date: string | null;
  is_active: boolean;
}

export interface OrgNode extends EmployeeMinimal {
  department: string | null;
  office: string | null;
  direct_reports: OrgNode[];
}
