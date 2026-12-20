BEGIN;
INSERT INTO authors(name) VALUES ('Stanislaw Lem'),('Jane Austen'),('Jules Verne'),('Jack London'),('H. G. Wells');
INSERT INTO genres(name) VALUES ('Sci-Fi'),('Romance'),('Adventure'),('Drama'),('Fantasy');
INSERT INTO books(author_id,title,isbn,year)
SELECT 1+(n-1)/6, titles[n],(9780000000000::bigint+n)::text, years[n]
FROM generate_series(1,30) n CROSS JOIN (SELECT ARRAY[
'Solaris','Eden','The Invincible','The Cyberiad','Fiasco','The Star Diaries',
'Emma','Persuasion','Pride and Prejudice','Sense and Sensibility','Mansfield Park','Northanger Abbey',
'The Mysterious Island','Around the World in Eighty Days','Journey to the Center of the Earth','Michael Strogoff','Five Weeks in a Balloon','Twenty Thousand Leagues Under the Seas',
'White Fang','Martin Eden','The Sea-Wolf','The Call of the Wild','The Iron Heel','The Star Rover',
'The Time Machine','The Invisible Man','The War of the Worlds','The Island of Doctor Moreau','The First Men in the Moon','The Food of the Gods'] titles,
ARRAY[1961,1959,1964,1965,1986,1957,1815,1817,1813,1811,1814,1817,1875,1872,1864,1876,1863,1870,1906,1909,1904,1903,1908,1915,1895,1897,1898,1896,1901,1904] years) data;
INSERT INTO book_genres SELECT id,(ARRAY[1,2,3,4,1])[author_id],1 FROM books;
INSERT INTO book_genres VALUES (4,5,2),(19,3,2),(18,1,2);
INSERT INTO users(email) SELECT 'reader'||n||'@example.org' FROM generate_series(1,10) n;
INSERT INTO profiles SELECT id,'Reader '||id FROM users;
INSERT INTO loans(book_id,user_id,issued_on,due_on,returned_on)
SELECT n,1+(n-1)%8,current_date-30,current_date+n-16,
 CASE WHEN n<=10 THEN current_date-22 END FROM generate_series(1,20) n;
COMMIT;
