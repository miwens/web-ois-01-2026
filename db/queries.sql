-- 1. Клубы и число их опубликованных мероприятий (включая клубы с нулём), по убыванию.
SELECT c.name,
       COUNT(e.id) FILTER (WHERE e.status = 'published') AS published
FROM clubs c
LEFT JOIN events e ON e.club_id = c.id
GROUP BY c.id, c.name
ORDER BY published DESC, c.name;

-- 2. Организаторы и клубы, которые они ведут, одной строкой через запятую по алфавиту.
SELECT u.full_name,
       string_agg(c.name, ', ' ORDER BY c.name) AS clubs
FROM users u
JOIN club_organizers co ON co.user_id = u.id
JOIN clubs c ON c.id = co.club_id
WHERE u.role = 'organizer'
GROUP BY u.id, u.full_name
ORDER BY u.full_name;

-- 3. Пользователи с двумя и более активными записями.
SELECT u.full_name,
       COUNT(r.id) AS count
FROM users u
JOIN registrations r ON r.user_id = u.id
WHERE r.status = 'active'
GROUP BY u.id, u.full_name
HAVING COUNT(r.id) >= 2
ORDER BY u.full_name;

-- 4. Загрузка аудиторий в ноябре 2026 (published и pending, cancelled не считаем).
SELECT r.name,
       COALESCE(ROUND(SUM(EXTRACT(EPOCH FROM (e.ends_at - e.starts_at))) / 3600, 2), 0) AS hours
FROM rooms r
LEFT JOIN events e ON e.room_id = r.id
  AND e.status IN ('published', 'pending')
  AND e.starts_at >= '2026-11-01'
  AND e.starts_at < '2026-12-01'
GROUP BY r.id, r.name
ORDER BY hours DESC;

-- 5. Мероприятия с тегом «IT» по времени начала.
SELECT e.id, e.title, e.starts_at
FROM events e
JOIN event_tags et ON et.event_id = e.id
JOIN tags t ON t.id = et.tag_id
WHERE t.name = 'IT'
ORDER BY e.starts_at;
