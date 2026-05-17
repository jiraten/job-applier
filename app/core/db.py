import aiosqlite
from pathlib import Path
from app.models.classes import JobCreate

class AsyncDB:
    def __init__(self, path: Path):
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    async def initialize(self) -> bool:
        if not self._conn:
            self._conn = await aiosqlite.connect(self.path)

        # In SQLite, foreign keys are disabled by default. You must enable them.
        await self._conn.execute("PRAGMA foreign_keys = ON;")

        # Await the script execution and use SQLite-native data types
        await self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                linkedin_company_id TEXT UNIQUE,
                name TEXT NOT NULL,
                industry TEXT,
                company_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                linkedin_job_id TEXT UNIQUE NOT NULL,
                company_id INTEGER REFERENCES companies(id),
                title TEXT NOT NULL,
                job_url TEXT NOT NULL,

                -- Location & Preferences
                city TEXT,
                state TEXT,
                country TEXT,
                is_remote INTEGER DEFAULT 0, -- 0 is false, 1 is true
                job_type TEXT,  
                job_level TEXT, 
                
                -- Compensation
                min_salary REAL,
                max_salary REAL,
                currency TEXT,
                interval TEXT,  
                
                -- Text Data
                description TEXT,
                extracted_emails TEXT, 
                
                -- Time Tracking
                date_posted TIMESTAMP,
                date_scraped TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id INTEGER REFERENCES jobs(id) ON DELETE CASCADE,
                
                -- Bot Lifecycle Status
                status TEXT NOT NULL DEFAULT 'queued', 
                
                -- Application metadata
                applied_at TIMESTAMP,
                resume_version_used TEXT, 
                generated_cover_letter TEXT,      
                error_log TEXT,                   
                
                UNIQUE(job_id) 
            );

            -- Indexes (Added IF NOT EXISTS to prevent crash on subsequent runs)
            CREATE INDEX IF NOT EXISTS idx_applications_status ON applications(status);
            CREATE INDEX IF NOT EXISTS idx_companies_name ON companies(name);
            CREATE INDEX IF NOT EXISTS idx_jobs_linkedin_id ON jobs(linkedin_job_id);
            CREATE INDEX IF NOT EXISTS idx_jobs_is_remote ON jobs(is_remote);
            CREATE INDEX IF NOT EXISTS idx_jobs_date_posted ON jobs(date_posted);
            """
        )
        await self._conn.commit()
        return True

    async def _lazy_load(self):
        if not self._conn:
            self._conn = await aiosqlite.connect(self.path)

    async def aclose(self):
        if self._conn:
            await self._conn.close()
            self._conn = None

    async def save_job(self, job: JobCreate) -> int:
        await self._lazy_load()
        
        query = """
            INSERT INTO jobs (
                linkedin_job_id, title, job_url, company_id, city, state, 
                country, is_remote, job_type, job_level, min_salary, 
                max_salary, currency, interval, description
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        values = (
            job.linkedin_job_id, job.title, job.job_url, job.company_id,
            job.city, job.state, job.country, job.is_remote,
            job.job_type, job.job_level, job.min_salary,
            job.max_salary, job.currency, job.interval, job.description
        )
        
        cursor = await self._conn.execute(query, values)
        await self._conn.commit()
        
        return cursor.lastrowid