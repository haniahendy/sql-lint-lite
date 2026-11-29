import unittest

from sqllint import lint_sql, tokenize


def rules_for(sql):
    return {f.rule for f in lint_sql(sql)}


class TestTokenizer(unittest.TestCase):
    def test_comments_and_strings_skipped(self):
        tokens = tokenize("select 'a,b' as x -- trailing, junk\nfrom t")
        texts = [t.text for t in tokens]
        self.assertIn("'a,b'", texts)
        self.assertNotIn("junk", texts)

    def test_positions(self):
        tokens = tokenize("select\n  x from t")
        self.assertEqual(tokens[1].line, 2)
        self.assertEqual(tokens[1].col, 3)


class TestRules(unittest.TestCase):
    def test_select_star_flagged(self):
        self.assertIn("no-select-star", rules_for("select * from t"))
        self.assertNotIn("no-select-star", rules_for("select a, b from t"))

    def test_star_in_count_ok(self):
        self.assertNotIn("no-select-star",
                         rules_for("select count(*) from t"))

    def test_implicit_join_flagged(self):
        self.assertIn("no-implicit-join",
                      rules_for("select a from t1, t2 where t1.id = t2.id"))
        self.assertNotIn("no-implicit-join",
                         rules_for("select a from t1 join t2 on t1.id = t2.id"))

    def test_comma_in_select_not_flagged(self):
        self.assertNotIn("no-implicit-join",
                         rules_for("select a, b from t1"))

    def test_update_delete_require_where(self):
        self.assertIn("write-requires-where", rules_for("update t set x = 1"))
        self.assertIn("write-requires-where", rules_for("delete from t"))
        self.assertNotIn("write-requires-where",
                         rules_for("delete from t where id = 1"))
        self.assertNotIn("write-requires-where",
                         rules_for("update t set x = 1 where id = 2"))

    def test_leading_wildcard_flagged(self):
        self.assertIn("no-leading-wildcard",
                      rules_for("select a from t where name like '%son'"))
        self.assertNotIn("no-leading-wildcard",
                         rules_for("select a from t where name like 'son%'"))

    def test_order_by_ordinal_flagged(self):
        self.assertIn("no-order-by-ordinal",
                      rules_for("select a from t order by 1"))
        self.assertNotIn("no-order-by-ordinal",
                         rules_for("select a from t order by a"))

    def test_double_equals_flagged(self):
        self.assertIn("no-double-equals",
                      rules_for("select a from t where x == 1"))

    def test_multiple_statements(self):
        findings = lint_sql("select * from t; delete from u;")
        self.assertEqual({f.rule for f in findings},
                         {"no-select-star", "write-requires-where"})

    def test_clean_sql_is_clean(self):
        sql = ("select o.id, u.name from orders o "
               "join users u on u.id = o.user_id "
               "where o.total > 100 order by o.id desc;")
        self.assertEqual(lint_sql(sql), [])


if __name__ == "__main__":
    unittest.main()
