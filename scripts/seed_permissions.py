from app.db.session import SessionLocal
from app.modules.permissions.seed import seed_permissions


def main() -> None:
    with SessionLocal() as db:
        seed_permissions(db)
    print("Seed de permissoes concluido.")


if __name__ == "__main__":
    main()
