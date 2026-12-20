-- 1
SELECT b.title,a.name,string_agg(g.name, ', ' ORDER BY bg.position) AS genres
FROM books b JOIN authors a ON a.id=b.author_id
JOIN book_genres bg ON bg.book_id=b.id JOIN genres g ON g.id=bg.genre_id
GROUP BY b.id,a.name ORDER BY b.id LIMIT 6;

-- 2
SELECT b.title,p.display_name,l.due_on,current_date-l.due_on AS days_late
FROM loans l JOIN books b ON b.id=l.book_id JOIN profiles p ON p.user_id=l.user_id
WHERE returned_on IS NULL AND due_on<current_date ORDER BY due_on;

-- 3
SELECT a.name,count(*) AS loans FROM authors a
JOIN books b ON b.author_id=a.id JOIN loans l ON l.book_id=b.id
GROUP BY a.id ORDER BY loans DESC,a.id LIMIT 3;

-- 4
SELECT email FROM users u WHERE NOT EXISTS
(SELECT FROM loans WHERE user_id=u.id) ORDER BY u.id;

-- 5
SELECT g.name,count(bg.book_id) AS titles FROM genres g
LEFT JOIN book_genres bg ON bg.genre_id=g.id GROUP BY g.id ORDER BY titles DESC,g.id;

-- 6
SELECT id,title,year FROM books ORDER BY year DESC,id LIMIT 5 OFFSET 5;

-- 7
SELECT b.title,b.copies-count(l.id) AS available FROM books b
LEFT JOIN loans l ON b.id=l.book_id AND l.returned_on IS NULL
GROUP BY b.id HAVING b.copies>count(l.id) ORDER BY b.id LIMIT 5;

-- 8
SELECT p.display_name,count(*) AS borrowed FROM profiles p
JOIN loans l ON p.user_id=l.user_id GROUP BY p.user_id ORDER BY borrowed DESC,p.user_id;

-- 9
SELECT avg(returned_on-issued_on) AS average_days FROM loans WHERE returned_on IS NOT NULL;

-- 10
SELECT title FROM books b JOIN book_genres bg ON b.id=bg.book_id
GROUP BY b.id HAVING count(*)>1 ORDER BY b.id;

-- 11
SELECT DISTINCT ON (author_id) author_id,title,year FROM books ORDER BY author_id,year DESC,id;

-- 12
SELECT count(*) FILTER(WHERE returned_on IS NOT NULL) AS returned,
count(*) FILTER(WHERE returned_on IS NULL AND due_on<current_date) AS overdue,
count(*) FILTER(WHERE returned_on IS NULL AND due_on>=current_date) AS current_loans FROM loans;
