# Hello-UDI SAMPLE OUTPUT - 2026-12-31

udi: prismata.hello-udi.sample-output.2026-12-31
version: 1.0.0
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/hello-udi/sample-output.2026-12-31.md

## Output

---

PS C:\Repository\Daniel\dev_local\PrismataSDK\apps> python .\hello_udi.py
┌────────────────────────────────────────────────────────────┐  ┌────────────────────────────────────────────────────────────┐
│ Left Test Pane                                             │  │ Right Test Pane                                            │
│                                                            │  │                                                            │
│[Test Menu]                                                 │  │                                                            │
│1) Test LH Pane                                             │  │                                                            │
│2) Test RH Pane                                             │  │                                                            │
│0) Quit                                                     │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
└────────────────────────────────────────────────────────────┘  └────────────────────────────────────────────────────────────┘
Selection: 2
┌────────────────────────────────────────────────────────────┐  ┌────────────────────────────────────────────────────────────┐
│ Left Test Pane                                             │  │ Right Test Pane                                            │
│                                                            │  │                                                            │
│                                                            │  │[Test Menu]                                                 │
│                                                            │  │1) Test LH Pane                                             │
│                                                            │  │2) Test RH Pane                                             │
│                                                            │  │0) Quit                                                     │
│                                                            │  │                                                            │
│                                                            │  │Hello to menu_item prismata.example.menu_item.test_rh from  │
│                                                            │  │prismata.example.capability.hello_udi                       │
│                                                            │  │Hello to menu prismata.example.menu.test_menu from          │
│                                                            │  │prismata.example.capability.hello_udi                       │
│                                                            │  │Hello to pane prismata.example.pane.rh_test from            │
│                                                            │  │prismata.example.capability.hello_udi                       │
│                                                            │  │Hello to ui_framework prismata.example.ui_framework.two_pane│
│                                                            │  │ from prismata.example.capability.hello_udi                 │
│                                                            │  │Hello to capability prismata.example.capability.hello_udi   │
│                                                            │  │from prismata.example.capability.hello_udi                  │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
└────────────────────────────────────────────────────────────┘  └────────────────────────────────────────────────────────────┘
Selection: 1
┌────────────────────────────────────────────────────────────┐  ┌────────────────────────────────────────────────────────────┐
│ Left Test Pane                                             │  │ Right Test Pane                                            │
│                                                            │  │                                                            │
│[Test Menu]                                                 │  │Hello to menu_item prismata.example.menu_item.test_rh from  │
│1) Test LH Pane                                             │  │prismata.example.capability.hello_udi                       │
│2) Test RH Pane                                             │  │Hello to menu prismata.example.menu.test_menu from          │
│0) Quit                                                     │  │prismata.example.capability.hello_udi                       │
│                                                            │  │Hello to pane prismata.example.pane.rh_test from            │
│Hello to menu_item prismata.example.menu_item.test_lh from  │  │prismata.example.capability.hello_udi                       │
│prismata.example.capability.hello_udi                       │  │Hello to ui_framework prismata.example.ui_framework.two_pane│
│Hello to menu prismata.example.menu.test_menu from          │  │ from prismata.example.capability.hello_udi                 │
│prismata.example.capability.hello_udi                       │  │Hello to capability prismata.example.capability.hello_udi   │
│Hello to pane prismata.example.pane.lh_test from            │  │from prismata.example.capability.hello_udi                  │
│prismata.example.capability.hello_udi                       │  │                                                            │
│Hello to ui_framework prismata.example.ui_framework.two_pane│  │                                                            │
│ from prismata.example.capability.hello_udi                 │  │                                                            │
│Hello to capability prismata.example.capability.hello_udi   │  │                                                            │
│from prismata.example.capability.hello_udi                  │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
│                                                            │  │                                                            │
└────────────────────────────────────────────────────────────┘  └────────────────────────────────────────────────────────────┘
Selection: 0
Goodbye.
PS C:\Repository\Daniel\dev_local\PrismataSDK\apps> 

---

## Principal Notes & Findings

runtime-date: 2026-12-31
app-version: 1.0.0

> Notes:

- 2 test selections made during this run.
- Prior to first selection, menu appeared within the LH Pane `Left Test Pane`.  *As expected.*
- First selection was **2) Test RH Pane**.
- Upon selection, *[Test Menu]* moved to the *[RH Pane]* along with the output produced by Hello-UDI.  *Satisfactory.*
- Text wrap successful within the pane.  This was validated and tested on another test run.  *As expected.*
- Pane auto-resizing successful between successive selections.  This was validated and tested on another test run.  *As expected.*
- Second selection was **1) Test LH Pane**.
- Upon second selection, *[Test Menu]* moved to the top of *[LH Pane]* along with the output produced by Hello-UDI underneath it.  *Satisfactory.*
- Upon second selection, output from the first selection stayed in the RH pane.  *As expected.*

---

| ID | Finding | Impact | Status |
| PF-001 | Terminal Output Scrolling | *LOW* | ⏸️ `DEFERRED` |

> Description:
Terminal output currently scrolls between menu selections rather than backbuffering and re-compositing the output onto a 
fixed position screen.  This can be corrected in a later version as it is useful for tracing terminal output.

---

| ID | Finding | Impact | Status |
| PF-002 | Application file-paths | *LOW* | 🟡 **CHANGE-REQ** |

> Description:
Application folder path is `PrismataSDK/apps/hello_udi_app/` with entrypoint `PrismataSDK/apps/hello_udi.py`.  
`_app` to be removed from folder pathname and `hello_udi` should be replaced with `hello-udi` in filenames.

---

| ID | Finding | Impact | Status |
| PF-003 | Pane Text Wrap | **HIGH** | ✅ `PASS` |

> Description:
Text wrapping works as expected

---

| ID | Finding | Impact | Status |
| PF-004 | Pane resizing | *MEDIUM* | ✅ `PASS` |

> Description:
Pane resizing in alignment with terminal window size as expected.

---

| ID | Finding | Impact | Status |
| | | | 🧪 *EXPERIMENTAL* |

> Description:

---

| ID | Finding | Impact | Status |
| | | | ⚠️ **WARNING** |

> Description:

---
