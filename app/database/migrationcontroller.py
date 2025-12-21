from database.migrations.migrate import run_migrations


def is_migration_on(db_path, mig=False):
    """
    Run migrations when mig flag is truthy.
    db_path is forwarded to the migration runner.
    """
    if mig:
        run_migrations(db_path)
        return 1
    return 0
