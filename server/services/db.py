import os
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager

DATABASE_URL = os.getenv("DATABASE_URL")

@contextmanager
def get_db():
    conn = psycopg2.connect(DATABASE_URL)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

@contextmanager
def get_cursor(dict_cursor=True):
    with get_db() as conn:
        cursor_factory = RealDictCursor if dict_cursor else None
        cur = conn.cursor(cursor_factory=cursor_factory)
        try:
            yield cur
        finally:
            cur.close()

def init_schema():
    with get_cursor(dict_cursor=False) as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                display_name VARCHAR(100),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            CREATE TABLE IF NOT EXISTS user_sessions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                token_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                expires_at TIMESTAMP WITH TIME ZONE NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
            CREATE INDEX IF NOT EXISTS idx_user_sessions_token_hash ON user_sessions(token_hash);
            CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

            CREATE TABLE IF NOT EXISTS missions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                goal TEXT NOT NULL,
                status VARCHAR(30) NOT NULL DEFAULT 'gathering_info',
                plan JSONB,
                context JSONB DEFAULT '{}',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            CREATE TABLE IF NOT EXISTS mission_messages (
                id SERIAL PRIMARY KEY,
                mission_id INTEGER NOT NULL REFERENCES missions(id) ON DELETE CASCADE,
                role VARCHAR(30) NOT NULL,
                agent_name VARCHAR(100),
                content TEXT NOT NULL,
                metadata JSONB DEFAULT '{}',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            CREATE INDEX IF NOT EXISTS idx_missions_user_id ON missions(user_id);
            CREATE INDEX IF NOT EXISTS idx_mission_messages_mission_id ON mission_messages(mission_id);

            CREATE TABLE IF NOT EXISTS mission_votes (
                id SERIAL PRIMARY KEY,
                mission_id INTEGER NOT NULL REFERENCES missions(id) ON DELETE CASCADE,
                topic TEXT NOT NULL,
                vote_type VARCHAR(30) NOT NULL DEFAULT 'decision',
                options JSONB NOT NULL DEFAULT '[]',
                votes JSONB NOT NULL DEFAULT '{}',
                result JSONB,
                status VARCHAR(20) NOT NULL DEFAULT 'open',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                resolved_at TIMESTAMP WITH TIME ZONE
            );
            CREATE INDEX IF NOT EXISTS idx_mission_votes_mission_id ON mission_votes(mission_id);

            CREATE TABLE IF NOT EXISTS mission_kits (
                id SERIAL PRIMARY KEY,
                mission_id INTEGER NOT NULL REFERENCES missions(id) ON DELETE CASCADE,
                landing_page TEXT,
                pricing_tiers TEXT,
                social_calendar TEXT,
                pitch_deck TEXT,
                storefront_guide TEXT,
                sales_tracking TEXT,
                setup_checklist TEXT,
                email_templates TEXT,
                generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                UNIQUE(mission_id)
            );

            CREATE TABLE IF NOT EXISTS mission_checklist_items (
                id SERIAL PRIMARY KEY,
                mission_id INTEGER NOT NULL REFERENCES missions(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                item_key VARCHAR(100) NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT FALSE,
                completed_at TIMESTAMP WITH TIME ZONE,
                UNIQUE(mission_id, user_id, item_key)
            );
            CREATE TABLE IF NOT EXISTS mission_checklist (
                id SERIAL PRIMARY KEY,
                mission_id INTEGER NOT NULL REFERENCES missions(id) ON DELETE CASCADE,
                label VARCHAR(200) NOT NULL,
                checked BOOLEAN NOT NULL DEFAULT FALSE,
                order_idx INTEGER NOT NULL DEFAULT 0,
                UNIQUE(mission_id, order_idx)
            );
            CREATE INDEX IF NOT EXISTS idx_mission_kits_mission_id ON mission_kits(mission_id);
            CREATE INDEX IF NOT EXISTS idx_mission_checklist_mission_id ON mission_checklist_items(mission_id);
            CREATE INDEX IF NOT EXISTS idx_mission_checklist_new ON mission_checklist(mission_id);

            CREATE TABLE IF NOT EXISTS wallet_networks (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                name VARCHAR(100) NOT NULL,
                symbol VARCHAR(20) NOT NULL,
                chain_id VARCHAR(50),
                rpc_url TEXT,
                explorer_url TEXT,
                network_type VARCHAR(20) NOT NULL DEFAULT 'evm',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            CREATE INDEX IF NOT EXISTS idx_wallet_networks_user_id ON wallet_networks(user_id);

            CREATE TABLE IF NOT EXISTS agent_network_assignments (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                agent_id VARCHAR(60) NOT NULL,
                network_id INTEGER NOT NULL REFERENCES wallet_networks(id) ON DELETE CASCADE,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                UNIQUE(user_id, agent_id, network_id)
            );
            CREATE INDEX IF NOT EXISTS idx_agent_assignments_user_id ON agent_network_assignments(user_id);

            CREATE TABLE IF NOT EXISTS swap_events (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                from_chain VARCHAR(20),
                to_chain VARCHAR(20),
                from_token VARCHAR(20),
                to_token VARCHAR(20),
                from_amount NUMERIC,
                to_amount_estimate NUMERIC,
                from_address VARCHAR(80),
                tx_hash VARCHAR(120),
                integrator_fee_usd NUMERIC,
                status VARCHAR(20) NOT NULL DEFAULT 'submitted',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            CREATE INDEX IF NOT EXISTS idx_swap_events_user_id ON swap_events(user_id);
            CREATE INDEX IF NOT EXISTS idx_swap_events_created_at ON swap_events(created_at);
        """)
