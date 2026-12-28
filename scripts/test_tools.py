from unittest import TestCase, main
import check_tools as t


class CatalogTests(TestCase):
    def test_groups_cover_both_catalogs(self):
        for version, count in [("63ga", 34), ("7ga", 50)]:
            ref = t.baseline(version)
            self.assertEqual(len(ref), count)
            data = {"tools": [dict(name=k, **v) for k, v in ref.items()]}
            covered = set()
            for task, names in t.TASKS.items():
                if set(names) <= ref.keys():
                    self.assertEqual(t.inspect(version, task, data)["status"], "CONTRACT_MATCH", task)
                    covered.update(names)
            self.assertEqual(covered, set(ref))
            self.assertEqual(t.inspect(version, "all", data)["status"], "CONTRACT_MATCH")
            data["tools"].pop()
            self.assertEqual(t.inspect(version, "all", data)["status"], "MISSING")

    def test_schema_changes(self):
        ref = t.baseline("7ga")
        name = "app_get"
        tool = dict(name=name, **ref[name])
        data = dict(tools=[tool, dict(name="app_restart", **ref["app_restart"])])
        tool["inputSchema"]["properties"]["appId"]["type"] = "integer"
        tool["annotations"]["idempotentHint"] = not tool["annotations"]["idempotentHint"]
        tool["outputSchema"] = {}
        self.assertEqual(
            set(t.inspect("7ga", "app", data)["differences"][name]),
            {"inputSchema", "outputSchema", "idempotentHint"},
        )

    def test_incomplete(self):
        data = dict(tools=[dict(name=k) for k in t.TASKS["model-read"]])
        self.assertEqual(t.inspect("7ga", "model-read", data)["status"], "REVIEW")
        self.assertEqual(
            t.inspect("7ga", "model-read", dict(result=dict(data, nextCursor="more")))["status"],
            "INCOMPLETE",
        )
        self.assertEqual(
            t.inspect("7ga", "model-read", dict(data, connected=False))["status"], "DISCONNECTED"
        )
        self.assertEqual(t.inspect("63ga", "runtime", data)["status"], "UNSUPPORTED")
        with self.assertRaises(ValueError):
            t.inspect("7ga", "flow", dict(tools=data["tools"] * 2))


if __name__ == "__main__":
    main()
