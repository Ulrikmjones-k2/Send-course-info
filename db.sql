-- CREATE TABLE instructors (
--     id INT IDENTITY(1,1) PRIMARY KEY,
--     office_id VARCHAR(100) NULL,                    -- Microsoft Office ID
--     user_principal_name VARCHAR(100) NULL,          -- Email/UPN for Office login
--     display_name VARCHAR(100) NULL,                 -- Full display name
--     email VARCHAR(100) NULL,                        -- Email address
--     created_at DATETIME DEFAULT GETDATE(),          -- Auto-set on creation
--     updated_at DATETIME DEFAULT GETDATE()           -- Auto-set on creation/update
-- );

-- INSERT INTO instructors (office_id, user_principal_name, display_name, email)
--   SELECT office_id, user_principal_name, display_name, email
--   FROM office_users
--   WHERE user_type = 'Instructor';

-- CREATE TABLE instructor_coursedates (
--       id INT IDENTITY(1,1) PRIMARY KEY,
--       instructor_id INT NOT NULL,
--       coursedate_id INT NOT NULL,
--       info_sent BIT NOT NULL DEFAULT 0,
--       created_at DATETIME DEFAULT GETDATE(),
--       updated_at DATETIME DEFAULT GETDATE(),

--       -- Foreign key constraints
--       CONSTRAINT FK_instructor_coursedates_instructor_id
--           FOREIGN KEY (instructor_id) REFERENCES instructors(id),
--       CONSTRAINT FK_instructor_coursedates_coursedate_id
--           FOREIGN KEY (coursedate_id) REFERENCES coursedates(id)