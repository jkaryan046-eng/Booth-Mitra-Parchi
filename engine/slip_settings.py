from dataclasses import dataclass, asdict
from pathlib import Path
import json
import re

@dataclass
class SlipSettings:
    election_name: str = ""
    election_date: str = ""
    election_time: str = ""
    polling_station: str = ""
    company_name: str = "Rohitaksh Tech & Media"
    company_email: str = "manishxvz@gmail.com"
    company_contacts: str = "9589295040, 9584995040"
    company_address: str = "New Purena, Raipur (C.G.) 492001"
    banner_path: str = ""
    logo_path: str = ""
    banner_size_pct: int = 100
    logo_size_pct: int = 15
    page_type: str = "A4"
    slips_per_page: int = 8
    box_color_hex: str = "#000000"
    crop_marks: bool = True
    page_numbers: bool = True
    plain_slip: bool = False

    def validate(self):
        if self.page_type not in ("A4", "A5", "Letter"):
            raise ValueError("Unsupported page type")
        if not 1 <= self.slips_per_page <= 24:
            raise ValueError("Slips per page must be 1-24")
        for value in (self.banner_size_pct, self.logo_size_pct):
            if not 0 <= value <= 100:
                raise ValueError("Image size must be 0-100 percent")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", self.box_color_hex):
            raise ValueError("Invalid border color")
        for value in (self.banner_path, self.logo_path):
            if value and not Path(value).is_file():
                raise ValueError("Image file not found: " + value)

    def save(self, path):
        self.validate()
        with Path(path).open("x", encoding="utf-8") as out:
            json.dump(asdict(self), out, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path):
        settings = cls(**json.loads(Path(path).read_text(encoding="utf-8")))
        settings.validate()
        return settings
