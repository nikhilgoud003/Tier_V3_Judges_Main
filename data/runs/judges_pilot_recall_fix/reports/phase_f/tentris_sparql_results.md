# Phase F — Tentris SPARQL (recall-fix pilot)

Endpoint: `http://127.0.0.1:9080/sparql`  
TTL: `data/runs/judges_pilot_recall_fix/rdf/judges.ttl`  
Datastore: `data/tentris_judges_recall_fix_data`  
Live `:9080` now serves this load. Archive kept: `data/tentris_judges_final_data`.

- Triples: **137024**
- Judge entities: **896** (= `clusters/judges_entities.jsonl`)

Raw JSON per query: `tentris_a_llm_merges_conf_lt_80.json`, `tentris_b_evidence_trail_named_judge.json`, `tentris_c_entity_count_per_court.json`, combined `tentris_sparql_raw.json`.

## (a) Tier3 merges with confidence < 80 — 0 bindings

```json
{
  "head": {
    "vars": [
      "dec",
      "method",
      "conf",
      "decision",
      "rationale",
      "from",
      "to"
    ]
  },
  "results": {
    "bindings": []
  }
}
```

## (b) Zagel evidence trail — 100 bindings

Full raw: `tentris_b_evidence_trail_named_judge.json`. First binding:

```json
{
  "judge": {
    "type": "uri",
    "value": "http://scales-kg.org/id/judge/SJ000020"
  },
  "pref": {
    "type": "literal",
    "value": "James B. Zagel"
  },
  "sjid": {
    "type": "literal",
    "value": "SJ000020"
  },
  "mention": {
    "type": "uri",
    "value": "http://scales-kg.org/id/mention/mnt_130bd54a6a01e35d"
  },
  "mname": {
    "type": "literal",
    "value": "James B. Zagel"
  },
  "case": {
    "type": "uri",
    "value": "http://scales-kg.org/id/case/ilnd%3B%3B1%3A08-cv-04169"
  },
  "ucid": {
    "type": "literal",
    "value": "ilnd;;1:08-cv-04169"
  },
  "dec": {
    "type": "uri",
    "value": "http://scales-kg.org/id/resolution/dec_00002174"
  },
  "method": {
    "type": "literal",
    "value": "tier0.fjc_nid_join"
  },
  "conf": {
    "type": "literal",
    "value": "100"
  },
  "rationale": {
    "type": "literal",
    "value": "Same FJC NID 1390251"
  }
}
```

## (c) Entities per court — 86 bindings

```json
{
  "head": {
    "vars": [
      "court",
      "n_entities"
    ]
  },
  "results": {
    "bindings": [
      {
        "court": {
          "type": "literal",
          "value": "ilnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "73",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "paed"
        },
        "n_entities": {
          "type": "literal",
          "value": "70",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "cacd"
        },
        "n_entities": {
          "type": "literal",
          "value": "35",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nysd"
        },
        "n_entities": {
          "type": "literal",
          "value": "33",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "txsd"
        },
        "n_entities": {
          "type": "literal",
          "value": "32",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "cand"
        },
        "n_entities": {
          "type": "literal",
          "value": "26",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "flmd"
        },
        "n_entities": {
          "type": "literal",
          "value": "25",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "njd"
        },
        "n_entities": {
          "type": "literal",
          "value": "23",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "gand"
        },
        "n_entities": {
          "type": "literal",
          "value": "23",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "azd"
        },
        "n_entities": {
          "type": "literal",
          "value": "22",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "flsd"
        },
        "n_entities": {
          "type": "literal",
          "value": "22",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nyed"
        },
        "n_entities": {
          "type": "literal",
          "value": "21",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "txwd"
        },
        "n_entities": {
          "type": "literal",
          "value": "20",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ohsd"
        },
        "n_entities": {
          "type": "literal",
          "value": "17",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "casd"
        },
        "n_entities": {
          "type": "literal",
          "value": "17",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "txnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "17",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "caed"
        },
        "n_entities": {
          "type": "literal",
          "value": "14",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "scd"
        },
        "n_entities": {
          "type": "literal",
          "value": "14",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "cod"
        },
        "n_entities": {
          "type": "literal",
          "value": "14",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nmd"
        },
        "n_entities": {
          "type": "literal",
          "value": "14",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mad"
        },
        "n_entities": {
          "type": "literal",
          "value": "14",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nywd"
        },
        "n_entities": {
          "type": "literal",
          "value": "13",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "13",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "txed"
        },
        "n_entities": {
          "type": "literal",
          "value": "12",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "pamd"
        },
        "n_entities": {
          "type": "literal",
          "value": "12",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ohnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "12",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "wawd"
        },
        "n_entities": {
          "type": "literal",
          "value": "12",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nvd"
        },
        "n_entities": {
          "type": "literal",
          "value": "11",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "laed"
        },
        "n_entities": {
          "type": "literal",
          "value": "11",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mdd"
        },
        "n_entities": {
          "type": "literal",
          "value": "11",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ksd"
        },
        "n_entities": {
          "type": "literal",
          "value": "10",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "moed"
        },
        "n_entities": {
          "type": "literal",
          "value": "10",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "vaed"
        },
        "n_entities": {
          "type": "literal",
          "value": "9",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mssd"
        },
        "n_entities": {
          "type": "literal",
          "value": "9",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "lawd"
        },
        "n_entities": {
          "type": "literal",
          "value": "8",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mied"
        },
        "n_entities": {
          "type": "literal",
          "value": "8",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nynd"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "kywd"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "tnmd"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ord"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "insd"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "gasd"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "tnwd"
        },
        "n_entities": {
          "type": "literal",
          "value": "7",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "akd"
        },
        "n_entities": {
          "type": "literal",
          "value": "6",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ctd"
        },
        "n_entities": {
          "type": "literal",
          "value": "6",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "lamd"
        },
        "n_entities": {
          "type": "literal",
          "value": "6",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "prd"
        },
        "n_entities": {
          "type": "literal",
          "value": "6",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "dcd"
        },
        "n_entities": {
          "type": "literal",
          "value": "6",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ilsd"
        },
        "n_entities": {
          "type": "literal",
          "value": "6",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ncmd"
        },
        "n_entities": {
          "type": "literal",
          "value": "5",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "idd"
        },
        "n_entities": {
          "type": "literal",
          "value": "5",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "hid"
        },
        "n_entities": {
          "type": "literal",
          "value": "5",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "tned"
        },
        "n_entities": {
          "type": "literal",
          "value": "5",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "iasd"
        },
        "n_entities": {
          "type": "literal",
          "value": "5",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "iand"
        },
        "n_entities": {
          "type": "literal",
          "value": "5",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mowd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "sdd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "gud"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "wvsd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "wiwd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "flnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "innd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "oknd"
        },
        "n_entities": {
          "type": "literal",
          "value": "4",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "msnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "pawd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nced"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "almd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "gamd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "mtd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "alnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "utd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "kyed"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "okwd"
        },
        "n_entities": {
          "type": "literal",
          "value": "3",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "arwd"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ared"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "vid"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "vawd"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "wied"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ilcd"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ndd"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "med"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "rid"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "ncwd"
        },
        "n_entities": {
          "type": "literal",
          "value": "2",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "wvnd"
        },
        "n_entities": {
          "type": "literal",
          "value": "1",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "waed"
        },
        "n_entities": {
          "type": "literal",
          "value": "1",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      },
      {
        "court": {
          "type": "literal",
          "value": "nhd"
        },
        "n_entities": {
          "type": "literal",
          "value": "1",
          "datatype": "http://www.w3.org/2001/XMLSchema#integer"
        }
      }
    ]
  }
}
```
