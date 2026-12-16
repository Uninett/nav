-- Development databases may already have these privileges, from when this script
-- was numbered sc.05.19.0004.sql.
INSERT INTO privilege (privilegename) VALUES
  ('portadmin_vlan'),
  ('portadmin_description'),
  ('portadmin_admin_status'),
  ('portadmin_poe'),
  ('portadmin_voice_vlan'),
  ('portadmin_trunk')
ON CONFLICT (privilegename) DO NOTHING;
