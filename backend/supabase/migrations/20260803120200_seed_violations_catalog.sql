-- Seed the violation types the AI pipeline currently detects (YOLOv8 classes).
-- statutory_section is left null here rather than guessing at legal citations;
-- fill in once confirmed against the applicable Motor Vehicles Act sections.

insert into public.violations_catalog (violation_type, statutory_section, fine_amount)
values
  ('no_helmet', null, 1035.00),
  ('signal_jump', null, 1000.00),
  ('triple_riding', null, 1200.00)
on conflict (violation_type) do nothing;
