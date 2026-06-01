
INSERT INTO lesson_types (name, color_code) VALUES
('Лекция', 'success'),('Практика', 'primary'),('Лабораторная', 'warning'),
('Экзамен', 'danger'),('Зачёт', 'purple'),('Консультация', 'info')
ON CONFLICT (name) DO NOTHING;


INSERT INTO lessons (subject_name, lesson_type_id, teacher_name, day_of_week, start_time, end_time, room_number, building, address)
VALUES 
('Базы данных', (SELECT id FROM lesson_types WHERE name='Лекция'), 'Иванов И.И.', 1, '09:00', '10:30', '301', 'Главный корпус', 'ул. Ленина, 1'),
('Web-разработка', (SELECT id FROM lesson_types WHERE name='Практика'), 'Петрова М.С.', 1, '10:40', '12:10', '108', 'Корпус Б', 'ул. Гагарина, 12'),
('Математика', (SELECT id FROM lesson_types WHERE name='Лекция'), 'Сидоров А.В.', 2, '09:00', '10:30', '215', 'Главный корпус', 'ул. Ленина, 1');