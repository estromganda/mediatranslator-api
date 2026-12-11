from api.database.db import DB

def create_database(verbose: bool=True):
    table = DB.table("projects")
    table.primary_key("id")
    table.add_string("source_file", size=256)
    table.add_string("source_lang", size=256)
    table.add_string("uuid", size=256)
    table.add_string("status", size=32)
    table.add_string("created_at", default="NULL", nullable=True)
    table.add_string("updated_at", default="NULL", nullable=True)
    table.create(verbose=verbose)

    table = DB.table("translations")
    table.primary_key("id")
    table.add_string("target_lang", size=256)
    table.add_string("uuid", size=256)
    table.add_string("status", size=32)
    table.add_int(name="project_id")
    table.foreign_key(colum="project_id", references="id", on="projects")
    table.add_string("created_at", default="NULL", nullable=True)
    table.add_string("updated_at", default="NULL", nullable=True)
    table.create(verbose=verbose)

    table = DB.table("translation_tasks")
    table.primary_key("id")
    table.add_string("uuid", size=256)
    table.add_string("name", size=256)
    table.add_double("progressing", default=0)
    table.add_string("status", size=32, default="padding")
    table.add_int(name="translation_id")
    table.foreign_key(colum="translation_id", references="id", on="translations")
    table.add_string("created_at", default="NULL", nullable=True)
    table.add_string("updated_at", default="NULL", nullable=True)
    table.create(verbose=verbose)


def main():
    create_database(verbose=True)
    print("Tables created")
    
if __name__ == "__main__":
    main()