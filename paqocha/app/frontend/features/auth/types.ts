export type Role = "user" | "admin" | "superadmin";

export type AuthenticatedUser = {
  id: string;
  email: string;
  role: Role;
  name: string | null;
  last_name: string | null;
};
