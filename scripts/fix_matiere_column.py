for table in ["supro_creneau", "supro_inscription", "supro_echeance"]:
    env.cr.execute("SELECT data_type FROM information_schema.columns WHERE table_name = %s AND column_name = 'matiere'", [table])
    row = env.cr.fetchone()
    if row and row[0] == "jsonb":
        env.cr.execute("ALTER TABLE %s ALTER COLUMN matiere TYPE varchar USING COALESCE(matiere->>'fr_FR', matiere->>'en_US')" % table)
        print("[OK] %s converti" % table)
    else:
        print("[--] %s deja correct" % table)
env.cr.commit()
print("Termine.")
