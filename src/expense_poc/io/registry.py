DATASETS = {
    "chi_reimb": {  # Chicago Employee Reimbursements (T&E analog)
        "type": "socrata",
        "id": "g5h3-jkgt",   # Socrata dataset id for reimbursements
        "kind": "reimb",
        "slug": "chi_reimb"
    },
    "chi_ap": {     # Chicago Vendor Payments (AP analog)
        "type": "socrata",
        "id": "s4vu-giwb",   # Socrata dataset id for payments
        "kind": "ap",
        "slug": "chi_ap"
    },
    "dc_pcard": {   # DC Purchase Card Transactions (P-Card analog)
        "type": "csv_url",
        "url": "https://opendata.dc.gov/api/download/v1/items/92842dceac234b9ca1a8266fcfd57de7/csv?layers=50",
        "kind": "pcard",
        "slug": "dc_pcard"
    }
}
