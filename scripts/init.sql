-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Games table
CREATE TABLE IF NOT EXISTS games (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    min_players INTEGER,
    max_players INTEGER,
    estimated_time INTEGER,
    difficulty VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Game rules table with sections
CREATE TABLE IF NOT EXISTS game_rules (
    id SERIAL PRIMARY KEY,
    game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
    section_title VARCHAR(255) NOT NULL,
    section_order INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Platform help content
CREATE TABLE IF NOT EXISTS platform_help (
    id SERIAL PRIMARY KEY,
    category VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Query logs for analytics
CREATE TABLE IF NOT EXISTS query_logs (
    id SERIAL PRIMARY KEY,
    query TEXT NOT NULL,
    response_type VARCHAR(50),
    cached BOOLEAN DEFAULT FALSE,
    response_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_game_rules_game_id ON game_rules(game_id);
CREATE INDEX IF NOT EXISTS idx_game_rules_embedding ON game_rules USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_platform_help_embedding ON platform_help USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_platform_help_category ON platform_help(category);
CREATE INDEX IF NOT EXISTS idx_query_logs_created_at ON query_logs(created_at);

-- Insert sample board games
INSERT INTO games (name, description, min_players, max_players, estimated_time, difficulty) VALUES
('Connect Four', 'A two-player connection game where players drop colored discs into a vertical grid', 2, 2, 10, 'Easy'),
('Chess', 'A strategic board game played on an 8x8 checkered board', 2, 2, 30, 'Hard'),
('Checkers', 'A classic board game where players move diagonal pieces to capture opponents', 2, 2, 20, 'Medium'),
('Tic-Tac-Toe', 'A simple paper-and-pencil game for two players on a 3x3 grid', 2, 2, 5, 'Easy'),
('Battleship', 'A strategy guessing game where players try to sink opponent''s fleet', 2, 2, 30, 'Medium')
ON CONFLICT (name) DO NOTHING;

-- Insert Connect Four rules
INSERT INTO game_rules (game_id, section_title, section_order, content) VALUES
(
    (SELECT id FROM games WHERE name = 'Connect Four'),
    'Objective',
    1,
    'The objective of Connect Four is to be the first player to form a horizontal, vertical, or diagonal line of four of your own discs.'
),
(
    (SELECT id FROM games WHERE name = 'Connect Four'),
    'Setup',
    2,
    'The game is played on a vertical board with 7 columns and 6 rows, totaling 42 slots. Each player chooses a color (typically red or yellow). The board starts empty.'
),
(
    (SELECT id FROM games WHERE name = 'Connect Four'),
    'Gameplay',
    3,
    'Players take turns dropping one disc into any column. The disc falls to the lowest available slot in that column. Red typically goes first. Players continue alternating turns.'
),
(
    (SELECT id FROM games WHERE name = 'Connect Four'),
    'Winning',
    4,
    'The first player to connect four of their discs in a row—horizontally, vertically, or diagonally—wins the game immediately.'
),
(
    (SELECT id FROM games WHERE name = 'Connect Four'),
    'Draw',
    5,
    'If all 42 slots are filled and neither player has connected four discs, the game is a draw.'
);

-- Insert Chess rules
INSERT INTO game_rules (game_id, section_title, section_order, content) VALUES
(
    (SELECT id FROM games WHERE name = 'Chess'),
    'Objective',
    1,
    'The objective of chess is to checkmate your opponent''s king, meaning the king is in a position to be captured and cannot escape.'
),
(
    (SELECT id FROM games WHERE name = 'Chess'),
    'Setup',
    2,
    'Chess is played on an 8x8 board with 64 squares alternating between light and dark colors. Each player starts with 16 pieces: 1 king, 1 queen, 2 rooks, 2 bishops, 2 knights, and 8 pawns. White pieces start on ranks 1 and 2, black pieces on ranks 7 and 8.'
),
(
    (SELECT id FROM games WHERE name = 'Chess'),
    'Piece Movement',
    3,
    'King moves one square in any direction. Queen moves any number of squares in any direction. Rook moves any number of squares horizontally or vertically. Bishop moves any number of squares diagonally. Knight moves in an L-shape (2 squares in one direction, 1 square perpendicular). Pawn moves forward one square (or two on first move), captures diagonally.'
),
(
    (SELECT id FROM games WHERE name = 'Chess'),
    'Special Moves',
    4,
    'Castling: King and rook move simultaneously under certain conditions. En passant: Special pawn capture. Promotion: Pawn reaching the opposite end becomes any piece (usually queen).'
),
(
    (SELECT id FROM games WHERE name = 'Chess'),
    'Winning',
    5,
    'Checkmate: King is under attack and has no legal move to escape. Resignation: Player concedes. Timeout: Player runs out of time (in timed games).'
);

-- Insert platform help content
INSERT INTO platform_help (category, title, content) VALUES
('Account', 'Creating an Account', 'To create an account, click the Sign Up button in the top right corner. Fill in your email, username, and password. Verify your email address to activate your account.'),
('Account', 'Resetting Password', 'Click on Forgot Password on the login page. Enter your email address and follow the instructions sent to your email to reset your password.'),
('Gameplay', 'Starting a Game', 'To start a game, go to the Games lobby, select your desired game, and click Play. You can choose to play against the computer or invite another player.'),
('Gameplay', 'Inviting Friends', 'From your profile or the game lobby, click on Invite Friend. Enter their username or email address to send an invitation to play.'),
('Navigation', 'Game History', 'Access your game history by clicking on your profile icon and selecting Game History. Here you can review past games and statistics.'),
('Navigation', 'Leaderboards', 'View leaderboards by clicking on the Leaderboards tab in the main menu. You can filter by game type and time period.'),
('Technical', 'Browser Compatibility', 'Our platform works best on Chrome, Firefox, Safari, and Edge. Ensure your browser is updated to the latest version for optimal performance.'),
('Technical', 'Troubleshooting Connection', 'If you experience connection issues, try refreshing the page, checking your internet connection, or clearing your browser cache.');

-- Note: Embeddings will be generated by the application on startup

