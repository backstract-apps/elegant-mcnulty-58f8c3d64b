

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-3de0ca51fa7342f186ba3e1a1e334b07-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2MzA5NjMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5NWUwLTM5MDEtNzE3NC05Nzg0LWEzZDI3ZjZiZDBhMyJdfSwicnciOnsibnMiOlsiMDE5ZTk1ZTAtMzkwMS03MTc0LTk3ODQtYTNkMjdmNmJkMGEzIl19fSwicmlkIjoiMGU5Yzc3OGQtZjI2MC00NzkxLTkzZTAtZGNlYjkyMzRlMzljIn0.Vqdmba_0si1fgksUzueuKR9A_OGTPntdU2w-THWv20xpI5Oye71EZR2qEBsMDdH0Z0a3-OgM3qaORturpIrGAQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

