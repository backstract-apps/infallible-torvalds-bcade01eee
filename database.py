

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-60e003a8320d4c899e3ce6603bcaae92-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzA2NDA0NDksInAiOnsicm9hIjp7Im5zIjpbIjQ3MmEwMzk5LWU4OGYtNDFiOS05MGE1LWZlMDVjY2Y1ZTRmZiJdfSwicnciOnsibnMiOlsiNDcyYTAzOTktZTg4Zi00MWI5LTkwYTUtZmUwNWNjZjVlNGZmIl19fSwicmlkIjoiZmVmYWYxMjktODg1Ny00ODI1LWJkNzQtYTMwYWMzNDUxMDllIn0.iAZXGHWmpvZmqEsNOQbUcHQpPHyIE5aRs81tbBZO2YSUE-v2tEZvViZqZvONnmy95PFgBTkbLpf8myxjq1S0Bg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

