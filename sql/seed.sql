INSERT INTO permissions(permission_name, description) VALUES
('manage_projects','Керування проєктами'),
('manage_veterans','Керування реєстром ветеранів'),
('view_reports','Перегляд звітів')
ON CONFLICT(permission_name) DO NOTHING;
INSERT INTO projects(project_name, description, start_date, end_date, status, budget) VALUES
('Підтримка ветеранів','Комплексна програма підтримки та адаптації ветеранів','2026-01-01','2026-12-31','active',250000),
('Родина поруч','Консультаційна підтримка членів родин ветеранів','2026-03-01',NULL,'active',90000)
ON CONFLICT(project_name) DO NOTHING;
INSERT INTO veterans(first_name,last_name,middle_name,contact_info,phone,veteran_status) VALUES
('Олександр','Коваленко','Іванович','Зв’язок через координатора','+380501112233','rehabilitation'),
('Андрій','Шевченко','Петрович','Зручний час для дзвінка — після 17:00','+380671234567','registered'),
('Сергій','Бондар','Миколайович','Електронна пошта координатора','+380931234567','completed')
ON CONFLICT DO NOTHING;
INSERT INTO project_veterans(project_id,veteran_id)
SELECT p.project_id,v.veteran_id FROM projects p CROSS JOIN veterans v
WHERE (p.project_name='Підтримка ветеранів' AND v.last_name IN ('Коваленко','Шевченко'))
   OR (p.project_name='Родина поруч' AND v.last_name='Бондар')
ON CONFLICT(project_id,veteran_id) DO NOTHING;
INSERT INTO assistance(project_id,veteran_id,assistance_type,description,amount,status)
SELECT pv.project_id,pv.veteran_id,'Реабілітаційна консультація','Первинна консультація та визначення потреб',1500,'provided'
FROM project_veterans pv JOIN veterans v USING(veteran_id)
WHERE v.last_name='Коваленко'
AND NOT EXISTS (SELECT 1 FROM assistance a WHERE a.project_id=pv.project_id AND a.veteran_id=pv.veteran_id);
