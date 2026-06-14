from __future__ import annotations

import os
import re
import sys
import tkinter as tk
import uuid
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


INVALID_FILENAME_CHARS = r'<>:"/\|?*'
APP_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "BatchRenamerAssistant"
SETTINGS_PATH = APP_DIR / "settings.json"
TEMPLATE_TOKEN_PATTERN = r"\{([A-Za-z_\u4e00-\u9fff][^{}]*)\}"
COLOR_BG = "#f4f7f7"
COLOR_PANEL = "#ffffff"
COLOR_TEXT = "#1f2933"
COLOR_MUTED = "#667085"
COLOR_ACCENT = "#167c73"
COLOR_ACCENT_DARK = "#0f5f58"
COLOR_BORDER = "#d7e3e1"
GENERIC_FIELD_KEYS = (
    "身份证号",
    "身份证",
    "证件号",
    "证件号码",
    "地址",
    "住址",
    "联系地址",
    "日期",
    "时间",
    "年月日",
    "出生日期",
    "性别",
    "部门",
    "岗位",
    "职务",
    "职位",
    "班级",
    "专业",
    "学院",
    "学校",
    "公司",
    "项目",
    "批次",
    "组别",
    "科室",
    "地区",
    "城市",
    "类别",
    "类型",
)


def resource_path(relative_path: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative_path
EXCLUDED_GENERIC_KEYS = {
    "姓名",
    "名字",
    "手机号",
    "手机",
    "电话",
    "学号",
    "编号",
    "名单",
    "名单如下",
    "备注",
    "说明",
    "注",
}
COMMON_SINGLE_SURNAMES = (
    "赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张孔曹严华金魏陶姜"
    "戚谢邹喻柏水窦章云苏潘葛奚范彭郎鲁韦昌马苗凤花方俞任袁柳鲍史唐费"
    "廉岑薛雷贺倪汤滕殷罗毕郝邬安常乐于时傅皮卞齐康伍余元卜顾孟平黄和"
    "穆萧尹姚邵湛汪祁毛禹狄米贝明臧计伏成戴谈宋庞熊纪舒屈项祝董梁杜阮"
    "蓝闵席季麻强贾路娄危江童颜郭梅盛林刁钟徐邱骆高夏蔡田胡凌霍虞万支"
    "柯昝管卢莫经房裘缪干解应宗丁宣邓郁单杭洪包诸左石崔吉龚程邢裴陆荣"
    "翁荀羊於惠甄曲家封芮羿储靳汲邴糜松井段富巫乌焦巴弓牧隗山谷车侯宓"
    "蓬全郗班仰秋仲伊宫宁仇栾暴甘斜厉戎祖武符刘景詹束龙叶幸司韶郜黎蓟"
    "薄印宿白怀蒲邰从鄂索咸籍赖卓蔺屠蒙池乔阴郁胥能苍双闻莘党翟谭贡劳"
    "逄姬申扶堵冉宰郦雍郤璩桑桂濮牛寿通边扈燕冀郏浦尚农温别庄晏柴瞿阎"
    "充慕连茹习宦艾鱼容向古易慎戈廖庾终暨居衡步都耿满弘匡国文寇广禄阙"
    "东欧利师巩聂关荆司"
)
COMMON_COMPOUND_SURNAMES = (
    "欧阳",
    "太史",
    "端木",
    "上官",
    "司马",
    "东方",
    "独孤",
    "南宫",
    "万俟",
    "闻人",
    "夏侯",
    "诸葛",
    "尉迟",
    "公羊",
    "赫连",
    "澹台",
    "皇甫",
    "宗政",
    "濮阳",
    "公冶",
    "太叔",
    "申屠",
    "公孙",
    "慕容",
    "仲孙",
    "钟离",
    "长孙",
    "宇文",
    "司徒",
    "鲜于",
    "司空",
    "闾丘",
    "子车",
    "亓官",
    "司寇",
    "巫马",
    "公西",
    "颛孙",
    "壤驷",
    "公良",
    "漆雕",
    "乐正",
    "宰父",
    "谷梁",
    "拓跋",
    "夹谷",
    "轩辕",
    "令狐",
    "段干",
    "百里",
    "呼延",
    "东郭",
    "南门",
    "羊舌",
    "微生",
)
NON_NAME_WORDS = (
    "身份证",
    "复印件",
    "扫描件",
    "申请表",
    "报名表",
    "登记表",
    "统计表",
    "信息表",
    "汇总表",
    "文件",
    "资料",
    "照片",
    "图片",
    "扫描",
    "复印",
    "附件",
    "报名",
    "作业",
    "证明",
    "合同",
    "表格",
    "名单",
    "信息",
    "学生",
    "客户",
    "人员",
    "姓名",
    "名字",
    "学号",
    "编号",
    "手机号",
    "手机",
    "电话",
    "如下",
    "班级",
    "年级",
    "学院",
    "专业",
    "学校",
    "公司",
    "部门",
    "岗位",
    "职务",
    "职位",
    "项目",
    "批次",
    "组别",
    "科室",
    "地区",
    "城市",
    "类别",
    "类型",
    "身份证号",
    "身份证",
    "证件号",
    "证件号码",
    "地址",
    "住址",
    "联系地址",
    "日期",
    "时间",
    "年月日",
    "出生日期",
    "性别",
    "材料",
    "文档",
    "班",
)


@dataclass(frozen=True)
class FileInfo:
    path: Path

    @property
    def stem(self) -> str:
        return self.path.stem

    @property
    def suffix(self) -> str:
        return self.path.suffix

    @property
    def name(self) -> str:
        return self.path.name


def item_type_label(path: Path) -> str:
    if path.is_dir():
        return "文件夹"
    suffix = path.suffix.lower().lstrip(".")
    if not suffix:
        return "文件"
    labels = {
        "pdf": "PDF",
        "doc": "Word",
        "docx": "Word",
        "ppt": "PPT",
        "pptx": "PPT",
        "txt": "Text",
        "text": "Text",
        "zip": "ZIP",
        "rar": "压缩包",
        "7z": "压缩包",
        "xlsx": "Excel",
        "xls": "Excel",
        "csv": "CSV",
    }
    return labels.get(suffix, suffix.upper())


def format_group_key(path: Path) -> str:
    if path.is_dir():
        return "__folder__"
    return path.suffix.lower() or "__no_ext__"


def filter_dominant_format(paths: list[Path]) -> tuple[list[Path], str]:
    if not paths:
        return [], ""
    counts = Counter(format_group_key(path) for path in paths)
    dominant_key, dominant_count = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0]),
    )[0]
    filtered = [path for path in paths if format_group_key(path) == dominant_key]
    label = item_type_label(filtered[0]) if filtered else ""
    return filtered, f"{label} {dominant_count}/{len(paths)}"


def load_settings() -> dict[str, object]:
    try:
        return json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_settings(settings: dict[str, object]) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")


@dataclass(frozen=True)
class ExtractedInfo:
    name: str = ""
    phone: str = ""
    student_id: str = ""
    custom: str = ""
    fields: dict[str, str] | None = None


@dataclass(frozen=True)
class RenamePreview:
    source: Path
    target: Path | None
    status: str
    extracted: ExtractedInfo
    warning: str = ""


@dataclass(frozen=True)
class FrequentField:
    category: str
    token: str
    value: str
    count: int
    example: str


@dataclass(frozen=True)
class SupplementalRecord:
    name: str = ""
    phone: str = ""
    student_id: str = ""
    custom: str = ""
    fields: dict[str, str] | None = None


@dataclass(frozen=True)
class ValidationProfile:
    student_id_lengths: set[int]
    phone_lengths: set[int]


def sanitize_filename_part(value: str) -> str:
    cleaned = "".join("_" if char in INVALID_FILENAME_CHARS else char for char in value)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned.rstrip(". ")


def normalize_template_result(value: str) -> str:
    cleaned = re.sub(r"([_\-\s]){2,}", r"\1", value)
    return cleaned.strip("_- ")


def parse_field_list(value: str) -> list[str]:
    fields: list[str] = []
    current: list[str] = []
    brace_depth = 0
    bracket_depth = 0
    escaped = False

    for char in value:
        if escaped:
            current.append(char)
            escaped = False
            continue
        if char == "\\":
            current.append(char)
            escaped = True
            continue
        if char == "{":
            brace_depth += 1
        elif char == "}" and brace_depth:
            brace_depth -= 1
        elif char == "[":
            bracket_depth += 1
        elif char == "]" and bracket_depth:
            bracket_depth -= 1

        if char in ",，;；\n\r" and brace_depth == 0 and bracket_depth == 0:
            field = "".join(current).strip()
            if field:
                fields.append(field)
            current = []
        else:
            current.append(char)

    field = "".join(current).strip()
    if field:
        fields.append(field)
    return sorted(set(fields), key=len, reverse=True)


def template_to_pattern(template: str, flexible_separators: bool = True) -> str:
    token_patterns = {
        "name": r"[\u4e00-\u9fff]{2,4}",
        "phone": r"1[3-9]\d{9}",
        "student_id": r"\d{6,20}",
        "身份证号": r"\d{17}[\dXx]",
        "身份证": r"\d{17}[\dXx]",
        "证件号": r"\d{17}[\dXx]",
        "证件号码": r"\d{17}[\dXx]",
        "日期": r"(?:19|20)\d{2}[年./_-]?\d{1,2}[月./_-]?\d{1,2}日?",
        "年月日": r"(?:19|20)\d{2}[年./_-]?\d{1,2}[月./_-]?\d{1,2}日?",
        "出生日期": r"(?:19|20)\d{2}[年./_-]?\d{1,2}[月./_-]?\d{1,2}日?",
        "时间": r"(?:[01]?\d|2[0-3])[:：时][0-5]\d(?:[:：分][0-5]\d秒?)?",
        "性别": r"[男女]",
        "seq": r"\d+",
        "stem": r".+?",
        "custom": r".+?",
    }
    pattern_parts: list[str] = []
    cursor = 0
    for match in re.finditer(TEMPLATE_TOKEN_PATTERN, template):
        pattern_parts.append(static_template_text_to_pattern(template[cursor : match.start()], flexible_separators))
        token = normalize_generic_key(match.group(1))
        pattern_parts.append(token_patterns.get(token, r".+?"))
        cursor = match.end()
    pattern_parts.append(static_template_text_to_pattern(template[cursor:], flexible_separators))
    return "".join(pattern_parts)


def template_to_value_pattern(template: str, source_value: str) -> str:
    extracted = extract_info(source_value)
    token_values = {
        "name": extracted.name,
        "phone": extracted.phone,
        "student_id": extracted.student_id,
        "custom": extracted.custom,
    }
    generic_fields = extract_generic_fields(source_value)
    pattern_parts: list[str] = []
    cursor = 0
    has_resolved_token = False

    for match in re.finditer(TEMPLATE_TOKEN_PATTERN, template):
        pattern_parts.append(static_template_text_to_pattern(template[cursor : match.start()]))
        token = normalize_generic_key(match.group(1))
        token_value = token_values.get(token) or generic_fields.get(token, "")
        if token_value:
            pattern_parts.append(re.escape(token_value))
            has_resolved_token = True
        else:
            pattern_parts.append(template_to_pattern(match.group(0)))
        cursor = match.end()
    pattern_parts.append(static_template_text_to_pattern(template[cursor:]))

    return "".join(pattern_parts) if has_resolved_token else ""


def static_template_text_to_pattern(text: str, flexible_separators: bool = True) -> str:
    if not text:
        return ""
    if flexible_separators and re.fullmatch(r"[\s_\-.,，。;；:：|/\\()（）\[\]【】]+", text):
        return r"[\s_\-.,，。;；:：|/\\()（）\[\]【】]*"
    return re.escape(text)


def looks_like_regex(value: str) -> bool:
    return bool(re.search(r"[\\^$.*+?()[\]{}|]", value))


def inferred_template_is_specific(template: str) -> bool:
    tokens = re.findall(TEMPLATE_TOKEN_PATTERN, template)
    static_text = re.sub(TEMPLATE_TOKEN_PATTERN, "", template).strip("_ -.")
    return len(tokens) >= 2 or (bool(static_text) and bool(tokens))


def remove_resolved_template_tokens(value: str, template: str) -> str:
    tokens = {normalize_generic_key(token) for token in re.findall(TEMPLATE_TOKEN_PATTERN, template)}
    if not tokens:
        return value

    extracted = extract_info(value)
    generic_fields = extract_generic_fields(value)
    token_values = {
        "name": extracted.name,
        "phone": extracted.phone,
        "student_id": extracted.student_id,
        "custom": extracted.custom,
        **generic_fields,
    }
    cleaned = value
    for token in tokens:
        token_value = token_values.get(token, "")
        if token_value:
            cleaned = cleaned.replace(token_value, " ")
    return cleaned


def remove_ignored_fields(value: str, ignored_fields: list[str]) -> str:
    cleaned = value
    for field in ignored_fields:
        if re.search(TEMPLATE_TOKEN_PATTERN, field):
            try:
                pattern = template_to_value_pattern(field, cleaned) or template_to_pattern(field)
                updated = re.sub(pattern, " ", cleaned)
                cleaned = remove_resolved_template_tokens(cleaned, field) if updated == cleaned else updated
            except re.error:
                cleaned = cleaned.replace(field, " ")
            continue

        try:
            inferred_template = infer_template_from_sample(field, "", "custom")
        except NameError:
            inferred_template = ""
        if inferred_template and inferred_template_is_specific(inferred_template):
            try:
                pattern = template_to_value_pattern(inferred_template, cleaned) or template_to_pattern(inferred_template)
                updated = re.sub(pattern, " ", cleaned)
                cleaned = remove_resolved_template_tokens(cleaned, inferred_template) if updated == cleaned else updated
                continue
            except re.error:
                pass
        if looks_like_regex(field):
            try:
                cleaned = re.sub(field, " ", cleaned)
                continue
            except re.error:
                pass
        cleaned = cleaned.replace(field, " ")
    return normalize_template_result(cleaned)


def extract_phone(text: str) -> str:
    match = re.search(r"(?<!\d)1[3-9]\d{9}(?!\d)", text)
    return match.group(0) if match else ""


def extract_id_card(text: str) -> str:
    match = re.search(r"(?<![0-9A-Za-z])\d{17}[\dXx](?![0-9A-Za-z])", text)
    return match.group(0).upper() if match else ""


def extract_student_id(text: str, phone: str = "") -> str:
    id_card = extract_id_card(text)
    candidates = re.findall(r"(?<!\d)\d{6,20}(?!\d)", text)
    for candidate in candidates:
        if candidate != phone and candidate != id_card and not (id_card and id_card.startswith(candidate)):
            return candidate
    return ""


def extract_chinese_name(text: str, phone: str = "", student_id: str = "") -> str:
    working = text
    for token in (phone, student_id):
        if token:
            working = working.replace(token, " ")

    # Prefer explicit labels first, then fall back to surname-based candidates.
    labeled = re.search(r"(?:姓名|名字|学生|客户|人员)[:：_\-\s]*([\u4e00-\u9fff]{2,4})", working)
    if labeled:
        return trim_name_candidate(labeled.group(1))

    for word in NON_NAME_WORDS:
        working = working.replace(word, " ")
    working = re.sub(r"[^\u4e00-\u9fff]+", " ", working)

    candidates: list[tuple[int, int, str]] = []
    for segment in re.findall(r"[\u4e00-\u9fff]{2,8}", working):
        for start in range(len(segment)):
            compound = segment[start : start + 2]
            if compound in COMMON_COMPOUND_SURNAMES:
                for length in (4, 3):
                    candidate = segment[start : start + length]
                    if is_valid_name_candidate(candidate):
                        candidates.append((score_name_candidate(candidate, segment, start), -start, candidate))
            single = segment[start]
            if single in COMMON_SINGLE_SURNAMES:
                for length in (3, 2):
                    candidate = segment[start : start + length]
                    if is_valid_name_candidate(candidate):
                        candidates.append((score_name_candidate(candidate, segment, start), -start, candidate))

    if candidates:
        return max(candidates)[2]
    return ""


def trim_name_candidate(value: str) -> str:
    cleaned = value
    changed = True
    while changed:
        changed = False
        for word in NON_NAME_WORDS:
            if cleaned.startswith(word):
                cleaned = cleaned[len(word) :]
                changed = True
            if cleaned.endswith(word):
                cleaned = cleaned[: -len(word)]
                changed = True
    return cleaned[:4]


def is_valid_name_candidate(candidate: str) -> bool:
    if len(candidate) < 2 or len(candidate) > 4:
        return False
    if any(word in candidate for word in NON_NAME_WORDS):
        return False
    if len(set(candidate)) == 1:
        return False
    return True


def score_name_candidate(candidate: str, segment: str, start: int) -> int:
    score = 10
    if len(candidate) == 2 and candidate[0] in "初高" and candidate[1] in "一二三四五六七八九十":
        score -= 8
    if start == 0:
        score += 2
    if len(candidate) == 3:
        score += 2
    if candidate[:2] in COMMON_COMPOUND_SURNAMES:
        score += 4
        if len(candidate) == 4:
            score += 3
    if start + len(candidate) == len(segment):
        score += 1
    return score


def extract_info(stem: str, custom_regex: str = "") -> ExtractedInfo:
    phone = extract_phone(stem)
    student_id = extract_student_id(stem, phone)
    name = extract_chinese_name(stem, phone, student_id)
    custom = ""

    if custom_regex.strip():
        try:
            match = re.search(custom_regex, stem)
            if match:
                custom = match.group(1) if match.groups() else match.group(0)
        except re.error:
            custom = ""

    return ExtractedInfo(name=name, phone=phone, student_id=student_id, custom=custom, fields={})


def attach_custom_field(info: ExtractedInfo, custom_field_name: str = "custom") -> ExtractedInfo:
    fields = dict(info.fields or {})
    field_name = normalize_generic_key(custom_field_name) or "custom"
    if info.custom:
        fields[field_name] = info.custom
    return ExtractedInfo(
        name=info.name,
        phone=info.phone,
        student_id=info.student_id,
        custom=info.custom,
        fields=fields,
    )


def parse_supplemental_records(
    text: str,
    custom_regex: str = "",
    custom_field_name: str = "custom",
) -> list[SupplementalRecord]:
    records: list[SupplementalRecord] = []
    seen: set[tuple[object, ...]] = set()

    for chunk in split_supplemental_chunks(text):
        info = attach_custom_field(extract_info(chunk, custom_regex), custom_field_name)
        generic_fields = extract_generic_fields(chunk)
        if not (info.phone or info.student_id or info.custom or generic_fields):
            continue

        key = (info.name, info.phone, info.student_id, info.custom, tuple(sorted(generic_fields.items())))
        if key in seen:
            continue
        seen.add(key)
        records.append(
            SupplementalRecord(
                name=info.name,
                phone=info.phone,
                student_id=info.student_id,
                custom=info.custom,
                fields=generic_fields,
            )
        )

    records = merge_supplemental_fragments(records)
    return records


def extract_generic_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    normalized = text.replace("\t", " ")
    normalized = re.sub(r"[，,；;|]+", "\n", normalized)

    for match in re.finditer(
        r"([\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z_]{1,12})\s*[:：=]\s*([^\s\n,，;；|]+)",
        normalized,
    ):
        key = normalize_generic_key(match.group(1))
        value = sanitize_filename_part(match.group(2).strip())
        if key and value and key not in EXCLUDED_GENERIC_KEYS:
            fields[key] = value

    key_pattern = "|".join(re.escape(key) for key in GENERIC_FIELD_KEYS)
    for match in re.finditer(
        rf"({key_pattern})\s+([^\s,，;；|:：=]+)",
        normalized,
    ):
        key = normalize_generic_key(match.group(1))
        value = sanitize_filename_part(match.group(2).strip())
        if key and value:
            fields.setdefault(key, value)

    fields.update(extract_auto_generic_fields(text, fields))
    return fields


def extract_auto_generic_fields(text: str, existing_fields: dict[str, str] | None = None) -> dict[str, str]:
    fields = dict(existing_fields or {})
    detected: dict[str, str] = {}

    id_card = extract_id_card(text)
    if id_card and not any(key in fields for key in ("身份证号", "身份证", "证件号", "证件号码")):
        detected["身份证号"] = id_card

    labeled_gender = re.search(r"(?:性别)\s*[:：=]?\s*([男女])", text)
    if labeled_gender and "性别" not in fields:
        detected["性别"] = labeled_gender.group(1)
    elif "性别" not in fields:
        separated_gender = re.search(r"(?:^|[\s_\-()（）\[\]【】])([男女])(?:$|[\s_\-()（）\[\]【】])", text)
        if separated_gender:
            detected["性别"] = separated_gender.group(1)

    date_patterns = [
        r"(?<!\d)(?:19|20)\d{2}[年./_-]\d{1,2}[月./_-]\d{1,2}日?(?!\d)",
        r"(?<!\d)(?:19|20)\d{6}(?!\d)",
    ]
    if not any(key in fields for key in ("日期", "年月日", "出生日期")):
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                detected["日期"] = sanitize_filename_part(match.group(0))
                break

    if "时间" not in fields:
        time_match = re.search(r"(?<!\d)(?:[01]?\d|2[0-3])[:：时][0-5]\d(?:[:：分][0-5]\d秒?)?(?!\d)", text)
        if time_match:
            detected["时间"] = sanitize_filename_part(time_match.group(0))

    if not any(key in fields for key in ("地址", "住址", "联系地址")):
        address_match = re.search(r"(?:联系地址|住址|地址)\s*[:：=]?\s*([\u4e00-\u9fffA-Za-z0-9#号栋单元室楼路街巷弄区县市省]{2,60})", text)
        if address_match:
            detected["地址"] = sanitize_filename_part(address_match.group(1))

    return detected


def normalize_generic_key(value: str) -> str:
    return re.sub(r"\s+", "", value.strip())


def split_supplemental_chunks(text: str) -> list[str]:
    normalized = text.replace("\t", " ")
    normalized = re.sub(r"[：:]", " ", normalized)
    lines = [line.strip() for line in normalized.splitlines() if line.strip()]
    chunks: list[str] = []

    for line in lines:
        # Keep each pasted row, but also split dense rows that contain several people.
        parts = [part.strip() for part in re.split(r"[；;|]+", line) if part.strip()]
        if len(parts) > 1:
            chunks.extend(parts)
        else:
            chunks.append(line)

    if not chunks:
        chunks = [text.strip()] if text.strip() else []
    return chunks


def merge_supplemental_fragments(records: list[SupplementalRecord]) -> list[SupplementalRecord]:
    changed = True
    merged = records[:]

    while changed:
        changed = False
        next_records: list[SupplementalRecord] = []
        used = [False] * len(merged)

        for index, record in enumerate(merged):
            if used[index]:
                continue

            current = record
            for other_index in range(index + 1, len(merged)):
                other = merged[other_index]
                if used[other_index]:
                    continue
                if can_merge_supplemental_records(current, other):
                    current = SupplementalRecord(
                        name=current.name or other.name,
                        phone=current.phone or other.phone,
                        student_id=current.student_id or other.student_id,
                        custom=current.custom or other.custom,
                        fields={**(other.fields or {}), **(current.fields or {})},
                    )
                    used[other_index] = True
                    changed = True

            used[index] = True
            next_records.append(current)
        merged = next_records

    unique: list[SupplementalRecord] = []
    seen: set[tuple[str, str, str, str]] = set()
    for record in merged:
        key = (record.name, record.phone, record.student_id, record.custom, tuple(sorted((record.fields or {}).items())))
        if key not in seen:
            seen.add(key)
            unique.append(record)
    return unique


def can_merge_supplemental_records(left: SupplementalRecord, right: SupplementalRecord) -> bool:
    shared = [
        left.name and right.name and left.name == right.name,
        left.phone and right.phone and left.phone == right.phone,
        left.student_id and right.student_id and left.student_id == right.student_id,
        left.custom and right.custom and left.custom == right.custom,
    ]
    conflict = [
        left.name and right.name and left.name != right.name,
        left.phone and right.phone and left.phone != right.phone,
        left.student_id and right.student_id and left.student_id != right.student_id,
        left.custom and right.custom and left.custom != right.custom,
    ]
    left_fields = left.fields or {}
    right_fields = right.fields or {}
    field_conflict = any(
        key in right_fields and right_fields[key] != value for key, value in left_fields.items()
    )
    return any(shared) and not any(conflict) and not field_conflict


def supplement_extracted_info(extracted: ExtractedInfo, records: list[SupplementalRecord]) -> ExtractedInfo:
    if not records:
        return extracted

    matched: SupplementalRecord | None = None
    best_score = 0
    for record in records:
        score = score_supplemental_match(extracted, record)
        if score > best_score:
            best_score = score
            matched = record

    if not matched:
        return extracted

    fields = {**(extracted.fields or {}), **(matched.fields or {})}
    return ExtractedInfo(
        name=matched.name or extracted.name,
        phone=matched.phone or extracted.phone,
        student_id=matched.student_id or extracted.student_id,
        custom=matched.custom or extracted.custom,
        fields=fields,
    )


def score_supplemental_match(extracted: ExtractedInfo, record: SupplementalRecord) -> int:
    score = 0
    if extracted.name and record.name:
        score += 5 if extracted.name == record.name else -4
    if extracted.phone and record.phone:
        score += 4 if extracted.phone == record.phone else -3
    if extracted.student_id and record.student_id:
        score += 4 if extracted.student_id == record.student_id else -2

    extracted_fields = extracted.fields or {}
    record_fields = record.fields or {}
    for key, value in extracted_fields.items():
        if key not in record_fields:
            continue
        score += 2 if record_fields[key] == value else -1
    return score


def build_validation_profile(
    files: list[Path],
    custom_regex: str = "",
    ignored_fields: list[str] | None = None,
    supplemental_records: list[SupplementalRecord] | None = None,
) -> ValidationProfile:
    ignored_fields = ignored_fields or []
    supplemental_records = supplemental_records or []
    student_lengths: Counter[int] = Counter()
    phone_lengths: Counter[int] = Counter()

    for record in supplemental_records:
        if record.student_id:
            student_lengths[len(record.student_id)] += 1
        if record.phone:
            phone_lengths[len(record.phone)] += 1

    for path in files:
        source_stem = remove_ignored_fields(path.stem, ignored_fields)
        info = extract_info(source_stem, custom_regex)
        if info.student_id:
            student_lengths[len(info.student_id)] += 1
        if info.phone:
            phone_lengths[len(info.phone)] += 1

    return ValidationProfile(
        student_id_lengths=dominant_lengths(student_lengths),
        phone_lengths=dominant_lengths(phone_lengths),
    )


def dominant_lengths(counter: Counter[int]) -> set[int]:
    if not counter:
        return set()
    max_count = max(counter.values())
    if max_count < 2:
        return set()
    return {length for length, count in counter.items() if count == max_count}


def validate_extracted_info(extracted: ExtractedInfo, profile: ValidationProfile) -> str:
    warnings: list[str] = []
    if extracted.student_id and profile.student_id_lengths and len(extracted.student_id) not in profile.student_id_lengths:
        expected = "/".join(str(length) for length in sorted(profile.student_id_lengths))
        warnings.append(f"学号长度疑似异常：{len(extracted.student_id)}位，常见为{expected}位")
    if extracted.phone and profile.phone_lengths and len(extracted.phone) not in profile.phone_lengths:
        expected = "/".join(str(length) for length in sorted(profile.phone_lengths))
        warnings.append(f"手机号长度疑似异常：{len(extracted.phone)}位，常见为{expected}位")
    return "；".join(warnings)


def describe_supplement_overrides(original: ExtractedInfo, supplemented: ExtractedInfo) -> str:
    fields: list[str] = []
    if original.name and supplemented.name and original.name != supplemented.name:
        fields.append("姓名")
    if original.phone and supplemented.phone and original.phone != supplemented.phone:
        fields.append("手机号")
    if original.student_id and supplemented.student_id and original.student_id != supplemented.student_id:
        fields.append("学号/编号")
    if original.custom and supplemented.custom and original.custom != supplemented.custom:
        fields.append("自定义字段")

    original_fields = original.fields or {}
    supplemented_fields = supplemented.fields or {}
    for key, value in original_fields.items():
        if key in supplemented_fields and supplemented_fields[key] != value:
            fields.append(key)

    if not fields:
        return ""
    return "已用补充信息覆盖：" + "、".join(fields)


def append_warning_status(status: str, warning: str) -> str:
    return f"{status}；{warning}" if warning else status


def delete_specific_chars(value: str, chars: str) -> str:
    if not chars:
        return value
    return value.translate({ord(char): None for char in chars})


def build_name_from_template(
    template: str,
    file_info: FileInfo,
    extracted: ExtractedInfo,
    index: int,
    stem_value: str | None = None,
) -> str:
    values = {
        "original": file_info.name,
        "stem": stem_value if stem_value is not None else file_info.stem,
        "ext": file_info.suffix.lstrip("."),
        "name": extracted.name,
        "phone": extracted.phone,
        "student_id": extracted.student_id,
        "custom": extracted.custom,
        "seq": f"{index:03d}",
    }
    values.update(extracted.fields or {})

    def replace_token(match: re.Match[str]) -> str:
        return values.get(match.group(1), "")

    return normalize_template_result(re.sub(r"\{([^{}]+)\}", replace_token, template))


def extract_field_candidates(stem: str, custom_regex: str = "", ignored_fields: list[str] | None = None) -> list[str]:
    ignored_fields = ignored_fields or []
    cleaned = remove_ignored_fields(stem, ignored_fields)
    extracted = extract_info(cleaned, custom_regex)
    generic_fields = extract_generic_fields(cleaned)
    candidates: list[str] = []

    for class_field in re.findall(r"(?:初|高|大)?[一二三四五六七八九十0-9]+班", cleaned):
        if class_field not in ignored_fields:
            candidates.append(class_field)

    for token in (extracted.name, extracted.phone, extracted.student_id, extracted.custom, *generic_fields.values()):
        if token:
            cleaned = cleaned.replace(token, " ")

    for word in ("姓名", "名字", "手机号", "电话", "学号", "编号", *generic_fields.keys()):
        cleaned = cleaned.replace(word, " ")
    cleaned = re.sub(r"[_\-()\[\]（）【】{}+,.，。;；、\s]+", " ", cleaned)

    for chunk in re.findall(r"[A-Za-z0-9\u4e00-\u9fff]{2,20}", cleaned):
        if chunk in ignored_fields:
            continue
        if chunk in {extracted.name, extracted.phone, extracted.student_id, extracted.custom}:
            continue
        if chunk in generic_fields or chunk in generic_fields.values():
            continue
        if any(value and (chunk in value or value in chunk) for value in generic_fields.values()):
            continue
        if re.fullmatch(r"\d{6,20}", chunk):
            continue
        candidates.append(chunk)
    return candidates


def sample_value_for_frequent_field(
    category: str,
    token: str,
    value: str,
    examples: dict[tuple[str, str, str], str],
) -> str:
    if value:
        return value
    example = examples.get((category, token, value), "")
    stem = Path(example).stem
    extracted = extract_info(stem)
    if token == "name":
        return extracted.name
    if token == "student_id":
        return extracted.student_id
    if token == "phone":
        return extracted.phone
    if token == "custom":
        return extracted.custom
    return extract_generic_fields(stem).get(token, token)


def find_frequent_fields(
    files: list[Path],
    custom_regex: str = "",
    ignored_fields: list[str] | None = None,
    limit: int = 30,
) -> list[FrequentField]:
    ignored_fields = ignored_fields or []
    counter: Counter[tuple[str, str, str]] = Counter()
    examples: dict[tuple[str, str, str], str] = {}

    def add_candidate(
        category: str,
        token: str,
        value: str,
        example: str,
        seen: set[tuple[str, str, str]],
        group_by_token: bool = False,
    ) -> None:
        if not value or value in ignored_fields:
            return
        key = (category, token, "" if group_by_token else value)
        if key in seen:
            return
        counter[key] += 1
        examples.setdefault(key, example)
        if group_by_token and not examples.get((category, token, value)):
            examples[(category, token, value)] = example
        seen.add(key)

    for path in files:
        seen_in_file: set[tuple[str, str, str]] = set()
        extracted = extract_info(path.stem, custom_regex)
        add_candidate("姓名", "name", extracted.name, path.name, seen_in_file, group_by_token=True)
        add_candidate("学号/编号", "student_id", extracted.student_id, path.name, seen_in_file, group_by_token=True)
        add_candidate("手机号", "phone", extracted.phone, path.name, seen_in_file, group_by_token=True)
        add_candidate("自定义字段", "custom", extracted.custom, path.name, seen_in_file, group_by_token=True)
        for key, value in extract_generic_fields(path.stem).items():
            add_candidate(key, key, value, path.name, seen_in_file, group_by_token=True)

        for candidate in extract_field_candidates(path.stem, custom_regex, ignored_fields):
            add_candidate("高频字段", candidate, candidate, path.name, seen_in_file)

    minimum_count = 2 if len(files) > 1 else 1
    fields = [
        FrequentField(
            category=category,
            token=token,
            value=sample_value_for_frequent_field(category, token, value, examples),
            count=count,
            example=examples[(category, token, value)],
        )
        for (category, token, value), count in counter.items()
        if count >= minimum_count
    ]
    fields = [
        field
        for field in fields
        if not any(
            field.value != other.value
            and field.value in other.value
            and field.count <= other.count
            and field.category == other.category
            for other in fields
        )
    ]
    category_rank = {
        "姓名": 0,
        "学号/编号": 1,
        "手机号": 2,
        "身份证号": 3,
        "身份证": 3,
        "证件号": 3,
        "证件号码": 3,
        "性别": 4,
        "日期": 5,
        "年月日": 5,
        "出生日期": 5,
        "时间": 6,
        "地址": 7,
        "住址": 7,
        "联系地址": 7,
        "自定义字段": 8,
        "高频字段": 9,
    }
    fields.sort(key=lambda item: (-item.count, category_rank.get(item.category, 9), item.value))
    return fields[:limit]


def infer_template_from_sample(
    sample_stem: str,
    custom_regex: str = "",
    custom_field_name: str = "custom",
) -> str:
    extracted = attach_custom_field(extract_info(sample_stem, custom_regex), custom_field_name)
    generic_fields = extract_generic_fields(sample_stem)
    custom_token_name = normalize_generic_key(custom_field_name) or "custom"
    tokens = [
        ("name", extracted.name),
        ("phone", extracted.phone),
        ("student_id", extracted.student_id),
        (custom_token_name, extracted.custom),
    ]
    tokens.extend(sorted(generic_fields.items(), key=lambda item: len(item[1]), reverse=True))
    replacements: list[tuple[int, int, str]] = []
    occupied: list[tuple[int, int]] = []

    for token_name, token_value in tokens:
        if not token_value:
            continue
        start = sample_stem.find(token_value)
        if start < 0:
            continue
        end = start + len(token_value)
        if any(start < used_end and end > used_start for used_start, used_end in occupied):
            continue
        replacements.append((start, end, f"{{{token_name}}}"))
        occupied.append((start, end))

    if not replacements:
        return ""

    inferred = sample_stem
    for start, end, token in sorted(replacements, reverse=True):
        inferred = f"{inferred[:start]}{token}{inferred[end:]}"
    return inferred


def make_unique_target(target: Path, source: Path, planned_targets: set[Path]) -> tuple[Path, bool]:
    if target == source:
        return target, False
    if not target.exists() and target not in planned_targets:
        return target, False

    for number in range(1, 10000):
        candidate = target.with_name(f"{target.stem}_{number:03d}{target.suffix}")
        if candidate == source:
            return candidate, True
        if not candidate.exists() and candidate not in planned_targets:
            return candidate, True
    raise RuntimeError("无法生成不重复的文件名")


def make_preview(
    files: list[Path],
    prefix: str = "",
    suffix: str = "",
    delete_chars: str = "",
    keep_mode: str = "none",
    template: str = "",
    custom_regex: str = "",
    custom_template: str = "",
    custom_field_name: str = "custom",
    ignored_fields: list[str] | None = None,
    supplemental_records: list[SupplementalRecord] | None = None,
) -> list[RenamePreview]:
    previews: list[RenamePreview] = []
    planned_targets: set[Path] = set()
    ignored_fields = ignored_fields or []
    supplemental_records = supplemental_records or []
    validation_profile = build_validation_profile(files, custom_regex, ignored_fields, supplemental_records)

    for index, path in enumerate(files, start=1):
        file_info = FileInfo(path)
        source_stem = file_info.stem
        base_info = attach_custom_field(extract_info(source_stem, custom_regex), custom_field_name)
        base_info = ExtractedInfo(
            name=base_info.name,
            phone=base_info.phone,
            student_id=base_info.student_id,
            custom=base_info.custom,
            fields={**extract_generic_fields(source_stem), **(base_info.fields or {})},
        )
        extracted = supplement_extracted_info(base_info, supplemental_records)
        warnings = [
            item
            for item in (
                describe_supplement_overrides(base_info, extracted),
                validate_extracted_info(extracted, validation_profile),
            )
            if item
        ]
        warning = "；".join(warnings)
        new_stem = source_stem

        if keep_mode == "name":
            new_stem = extracted.name
        elif keep_mode == "name_student_id":
            new_stem = normalize_template_result(f"{extracted.name}{extracted.student_id}")
        elif keep_mode == "phone":
            new_stem = extracted.phone
        elif keep_mode == "student_id":
            new_stem = extracted.student_id
        elif keep_mode == "custom":
            if custom_template.strip():
                new_stem = build_name_from_template(custom_template, file_info, extracted, index, source_stem)
            else:
                new_stem = extracted.custom
        elif template.strip():
            new_stem = build_name_from_template(template, file_info, extracted, index, source_stem)

        new_stem = delete_specific_chars(new_stem, delete_chars)
        new_stem = f"{prefix}{new_stem}{suffix}"

        before_ignored_stem = new_stem
        new_stem = remove_ignored_fields(new_stem, ignored_fields)
        new_stem = sanitize_filename_part(new_stem)
        if not new_stem:
            previews.append(RenamePreview(path, path, append_warning_status("信息不足，保持原名", warning), extracted, warning))
            continue

        target = path.with_name(f"{new_stem}{file_info.suffix}")
        try:
            target, renamed_for_duplicate = make_unique_target(target, path, planned_targets)
        except RuntimeError:
            previews.append(RenamePreview(path, None, append_warning_status("无法生成不重复名称", warning), extracted, warning))
            continue

        if target == path:
            previews.append(RenamePreview(path, target, append_warning_status("无变化", warning), extracted, warning))
            continue

        planned_targets.add(target)
        status = "自动加序号避免重复" if renamed_for_duplicate else "可重命名"
        previews.append(RenamePreview(path, target, append_warning_status(status, warning), extracted, warning))

    return previews


class BatchRenamerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("文件批量重命名助手")
        self.geometry("1160x700")
        self.minsize(980, 600)
        self.configure(bg=COLOR_BG)

        self.files: list[Path] = []
        self.previews: list[RenamePreview] = []
        self.rename_history: list[tuple[Path, Path]] = []
        self.settings = load_settings()

        self.prefix_var = tk.StringVar()
        self.suffix_var = tk.StringVar()
        self.delete_var = tk.StringVar()
        self.keep_mode_var = tk.StringVar(value="none")
        self.applied_custom_regex = ""
        self.applied_custom_template = ""
        self.template_var = tk.StringVar(value="{student_id}_{name}_{phone}")
        self.template_display_var = tk.StringVar()
        self.updating_template_display = False
        self.allow_mixed_formats_var = tk.BooleanVar(value=False)
        self.frequent_fields: list[FrequentField] = []
        self.supplement_text_value = ""
        self.supplement_enabled = False
        self.supplement_status_var = tk.StringVar(value="信息补充：未启用")
        self.field_option_vars: dict[str, tk.BooleanVar] = {}
        self.selected_field_order: list[str] = []
        self.manual_field_options: list[FrequentField] = []
        self.fixed_value_var = tk.StringVar()
        self.window_icon_image: tk.PhotoImage | None = None

        self._load_settings_into_state()
        self._setup_style()
        self._load_asset_images()
        self._set_window_icon()
        self._build_ui()
        self._update_supplement_status()
        self._refresh_preview()

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        for theme in ("vista", "xpnative", "default"):
            try:
                style.theme_use(theme)
                break
            except tk.TclError:
                continue

        default_font = ("Microsoft YaHei UI", 10)
        section_font = ("Microsoft YaHei UI", 11, "bold")
        self.option_add("*Font", default_font)

        style.configure(".", font=default_font)
        style.configure("App.TFrame", background=COLOR_BG)
        style.configure("Toolbar.TFrame", background=COLOR_BG)
        style.configure("Panel.TFrame", background=COLOR_PANEL)
        style.configure("Muted.TLabel", background=COLOR_BG, foreground=COLOR_MUTED)
        style.configure("PanelMuted.TLabel", background=COLOR_PANEL, foreground=COLOR_MUTED)
        style.configure("Field.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXT)
        style.configure("Section.TLabel", background=COLOR_PANEL, foreground=COLOR_ACCENT_DARK, font=section_font)
        style.configure("Toolbar.TCheckbutton", background=COLOR_BG)
        style.configure("Panel.TCheckbutton", background=COLOR_PANEL)
        style.configure("Panel.TRadiobutton", background=COLOR_PANEL)
        style.configure("Treeview", rowheight=28, background="#ffffff", fieldbackground="#ffffff", foreground=COLOR_TEXT)
        style.configure("Treeview.Heading", background="#e6f0ef", foreground=COLOR_TEXT, font=("Microsoft YaHei UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#cde8e4")], foreground=[("selected", COLOR_TEXT)])

    def _load_asset_images(self) -> None:
        icon_path = resource_path("assets/app_icon.png")
        if icon_path.exists():
            self.window_icon_image = tk.PhotoImage(file=str(icon_path))

    def _set_window_icon(self) -> None:
        icon_path = resource_path("assets/app_icon.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
                return
            except tk.TclError:
                pass
        if self.window_icon_image:
            try:
                self.iconphoto(True, self.window_icon_image)
            except tk.TclError:
                pass

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(self, padding=(12, 10), style="Toolbar.TFrame")
        toolbar.grid(row=0, column=0, sticky="ew")
        toolbar.columnconfigure(4, weight=1)

        ttk.Button(toolbar, text="选择文件", command=self._choose_files).grid(
            row=0, column=0, padx=(0, 8)
        )
        ttk.Button(toolbar, text="选择文件夹内容", command=self._choose_folder).grid(row=0, column=1, padx=(0, 8))
        ttk.Checkbutton(
            toolbar,
            text="导入多格式",
            variable=self.allow_mixed_formats_var,
            style="Toolbar.TCheckbutton",
        ).grid(
            row=0, column=2, padx=(0, 8)
        )
        ttk.Button(toolbar, text="清空", command=self._clear_files).grid(row=0, column=3, padx=(0, 16))
        self.count_label = ttk.Label(toolbar, text="已选择 0 个项目", style="Muted.TLabel")
        self.count_label.grid(row=0, column=4, sticky="w")
        self.supplement_status_label = ttk.Label(toolbar, textvariable=self.supplement_status_var, style="Muted.TLabel")
        self.supplement_status_label.grid(row=0, column=5, sticky="e", padx=(16, 8))
        ttk.Button(toolbar, text="信息补充", command=self._open_supplement_dialog).grid(row=0, column=6)

        main = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main.grid(row=1, column=0, sticky="nsew")

        controls = ttk.Frame(main, padding=12, width=330, style="Panel.TFrame")
        controls.columnconfigure(1, weight=1)
        controls.grid_propagate(False)
        main.add(controls, weight=0)

        preview_area = ttk.Frame(main, padding=(0, 12, 12, 12), style="App.TFrame")
        preview_area.columnconfigure(0, weight=1)
        preview_area.rowconfigure(0, weight=1)
        main.add(preview_area, weight=1)

        action_bar = ttk.Frame(preview_area, style="App.TFrame")
        action_bar.grid(row=2, column=0, columnspan=2, sticky="e", pady=(10, 0))
        action_bar.columnconfigure(0, weight=1)
        ttk.Button(action_bar, text="应用修改", command=self._apply_changes).grid(
            row=0, column=1, padx=(0, 8)
        )
        ttk.Button(action_bar, text="批量还原", command=self._restore_last_rename).grid(row=0, column=2)

        ttk.Label(controls, text="普通处理", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        self._entry(controls, "前缀", self.prefix_var, 1)
        self._entry(controls, "后缀", self.suffix_var, 2)
        self._entry(controls, "删除字符", self.delete_var, 3)

        ttk.Separator(controls).grid(row=4, column=0, columnspan=2, sticky="ew", pady=14)
        ttk.Label(controls, text="快捷处理", style="Section.TLabel").grid(row=5, column=0, columnspan=2, sticky="w", pady=(0, 8))

        options = [
            ("只保留姓名和学号/编号", "name_student_id"),
            ("只保留识别到的姓名", "name"),
            ("只保留识别到的手机号", "phone"),
            ("只保留识别到的学号/编号", "student_id"),
        ]
        for offset, (text, value) in enumerate(options, start=6):
            ttk.Radiobutton(
                controls,
                text=text,
                value=value,
                variable=self.keep_mode_var,
                style="Panel.TRadiobutton",
                command=self._on_keep_mode_changed,
            ).grid(row=offset, column=0, columnspan=2, sticky="w", pady=2)

        ttk.Separator(controls).grid(row=10, column=0, columnspan=2, sticky="ew", pady=14)
        ttk.Label(controls, text="自定义处理", style="Section.TLabel").grid(row=11, column=0, columnspan=2, sticky="w", pady=(0, 8))
        self._entry(controls, "生成样例", self.template_display_var, 12)
        self.field_options_frame = ttk.Frame(controls)
        self.field_options_frame.configure(style="Panel.TFrame")
        self.field_options_frame.grid(row=13, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        self.field_options_frame.columnconfigure(0, weight=1)
        self.field_options_frame.columnconfigure(1, weight=1)
        self.field_options_frame.columnconfigure(2, weight=1)

        custom_option_row = ttk.Frame(controls, style="Panel.TFrame")
        custom_option_row.grid(row=14, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        custom_option_row.columnconfigure(0, weight=1)
        tk.Entry(
            custom_option_row,
            textvariable=self.fixed_value_var,
            width=18,
            bg="#ffffff",
            fg=COLOR_TEXT,
            insertbackground=COLOR_TEXT,
            relief=tk.SOLID,
            bd=1,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_ACCENT,
        ).grid(row=0, column=0, sticky="ew")
        ttk.Button(custom_option_row, text="添加指定字符", command=self._add_manual_field_option).grid(
            row=0, column=1, padx=(6, 0)
        )

        ttk.Button(controls, text="用选中项作模板", command=self._use_selected_item_as_template).grid(
            row=15, column=0, columnspan=2, sticky="ew", pady=(6, 2)
        )
        ttk.Button(controls, text="从磁盘选择规范样本", command=self._choose_sample_template).grid(
            row=16, column=0, columnspan=2, sticky="ew", pady=(2, 2)
        )

        columns = ("type", "old", "new", "status", "name", "phone", "student_id")
        self.tree = ttk.Treeview(preview_area, columns=columns, show="headings", height=20)
        self.tree.heading("type", text="类型")
        self.tree.heading("old", text="原文件名")
        self.tree.heading("new", text="新文件名")
        self.tree.heading("status", text="状态")
        self.tree.heading("name", text="姓名")
        self.tree.heading("phone", text="手机号")
        self.tree.heading("student_id", text="学号/编号")
        self.tree.column("type", width=70, anchor="center")
        self.tree.column("old", width=270, anchor="w")
        self.tree.column("new", width=270, anchor="w")
        self.tree.column("status", width=140, anchor="center")
        self.tree.column("name", width=90, anchor="center")
        self.tree.column("phone", width=120, anchor="center")
        self.tree.column("student_id", width=120, anchor="center")

        yscroll = ttk.Scrollbar(preview_area, orient=tk.VERTICAL, command=self.tree.yview)
        xscroll = ttk.Scrollbar(preview_area, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        self.tree.tag_configure("ready", background="#edf8f6", foreground="#11645e")
        self.tree.tag_configure("same", background="#f8fafc", foreground=COLOR_MUTED)
        self.tree.tag_configure("warn", background="#fff8ea", foreground="#8a5a12")
        self.tree.tag_configure("error", background="#fff1f2", foreground="#a23b3b")

        for var in (
            self.prefix_var,
            self.suffix_var,
            self.delete_var,
        ):
            var.trace_add("write", lambda *_: self._refresh_preview())
        self.template_display_var.trace_add("write", lambda *_: self._on_template_display_changed())

    def _entry(self, parent: ttk.Frame, label: str, variable: tk.StringVar, row: int) -> None:
        ttk.Label(parent, text=label, style="Field.TLabel").grid(row=row, column=0, sticky="w", pady=4, padx=(0, 8))
        tk.Entry(
            parent,
            textvariable=variable,
            width=32,
            bg="#ffffff",
            fg=COLOR_TEXT,
            insertbackground=COLOR_TEXT,
            relief=tk.SOLID,
            bd=1,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_ACCENT,
        ).grid(row=row, column=1, sticky="ew", pady=4)

    def _load_settings_into_state(self) -> None:
        self.prefix_var.set(str(self.settings.get("prefix", "")))
        self.suffix_var.set(str(self.settings.get("suffix", "")))
        self.delete_var.set(str(self.settings.get("delete_chars", "")))
        self.template_var.set(str(self.settings.get("template", "{student_id}_{name}_{phone}")))
        self.template_display_var.set(str(self.settings.get("template_sample", self.template_var.get())))
        self.allow_mixed_formats_var.set(bool(self.settings.get("allow_mixed_formats", False)))
        self.supplement_text_value = str(self.settings.get("supplement_text", ""))
        self.supplement_enabled = bool(self.settings.get("supplement_enabled", False)) and bool(self.supplement_text_value)
        keep_mode = str(self.settings.get("keep_mode", "none"))
        if keep_mode == "template":
            keep_mode = "none"
        if keep_mode == "custom":
            keep_mode = "none"
        if keep_mode in {"none", "name", "name_student_id", "phone", "student_id"}:
            self.keep_mode_var.set(keep_mode)
        self.applied_custom_regex = ""
        self.applied_custom_template = ""

    def _save_settings_from_state(self) -> None:
        save_settings(
            {
                "prefix": self.prefix_var.get(),
                "suffix": self.suffix_var.get(),
                "delete_chars": self.delete_var.get(),
                "template": self.template_var.get(),
                "template_sample": self.template_display_var.get(),
                "keep_mode": self.keep_mode_var.get(),
                "allow_mixed_formats": self.allow_mixed_formats_var.get(),
                "supplement_text": self.supplement_text_value,
                "supplement_enabled": self.supplement_enabled,
            }
        )

    def _choose_files(self) -> None:
        chosen = filedialog.askopenfilenames(
            title="选择要重命名的文件",
            filetypes=[
                ("常见文件", "*.pdf *.doc *.docx *.ppt *.pptx *.txt *.text *.zip *.rar *.7z *.xls *.xlsx *.csv"),
                ("所有文件", "*.*"),
            ],
        )
        if not chosen:
            return
        items = [Path(item) for item in chosen]
        if not self.allow_mixed_formats_var.get():
            items, summary = filter_dominant_format(items)
            if summary and len(items) < len(chosen):
                messagebox.showinfo("已按最多格式导入", f"默认仅导入数量最多的格式：{summary}\n如需全部导入，请勾选“导入多格式”。")
        self.files = items
        self._auto_apply_detected_template()
        self._refresh_preview()

    def _choose_folder(self) -> None:
        folder = filedialog.askdirectory(title="选择包含文件的文件夹")
        if not folder:
            return
        items = [item for item in Path(folder).iterdir() if item.is_file() or item.is_dir()]
        items.sort(key=lambda item: item.name.lower())
        if not self.allow_mixed_formats_var.get():
            items, summary = filter_dominant_format(items)
            if summary:
                messagebox.showinfo("已按最多格式导入", f"默认仅导入数量最多的格式：{summary}\n如需全部导入，请勾选“导入多格式”。")
        self.files = items
        self.files.sort(key=lambda item: item.name.lower())
        self._auto_apply_detected_template()
        self._refresh_preview()

    def _choose_sample_template(self) -> None:
        chosen = filedialog.askopenfilename(title="选择一份规范命名的样本文件")
        if not chosen:
            return

        sample = Path(chosen)
        self._apply_sample_template(sample.stem)

    def _use_selected_item_as_template(self) -> None:
        preview = self._selected_preview()
        if not preview:
            messagebox.showinfo("未选择项目", "请先在右侧预览表中选择一个已经命名规范的项目。")
            return
        self._apply_sample_template(preview.source.stem)

    def _apply_sample_template(self, sample_stem: str) -> None:
        template = infer_template_from_sample(
            sample_stem,
            self._active_custom_regex(),
            "custom",
        )
        if not template:
            messagebox.showwarning(
                "无法识别样本",
                "没有从样本名称中识别到姓名、手机号、学号/编号或自定义处理内容。",
            )
            return

        self.template_var.set(template)
        self._set_template_display(sample_stem)
        self.keep_mode_var.set("none")
        self._refresh_preview()

    def _selected_preview(self) -> RenamePreview | None:
        selection = self.tree.selection()
        if not selection:
            return None
        try:
            index = int(selection[0])
        except ValueError:
            return None
        if 0 <= index < len(self.previews):
            return self.previews[index]
        return None

    def _reset_custom_naming(self) -> None:
        self.template_var.set("")
        self._set_template_display("")
        self.selected_field_order = []
        for var in self.field_option_vars.values():
            var.set(False)

    def _on_keep_mode_changed(self) -> None:
        if self.keep_mode_var.get() != "none":
            self._reset_custom_naming()
        self._refresh_preview()

    def _field_option_key(self, field: FrequentField) -> str:
        return f"{field.category}|{field.token}"

    def _field_by_key(self, key: str) -> FrequentField | None:
        for field in [*self.frequent_fields, *self.manual_field_options]:
            if self._field_option_key(field) == key:
                return field
        return None

    def _selected_frequent_fields(self) -> list[FrequentField]:
        selected: list[FrequentField] = []
        for key in self.selected_field_order:
            field = self._field_by_key(key)
            if field:
                selected.append(field)
        return selected

    def _frequent_fields_sample(self, fields: list[FrequentField]) -> str:
        return normalize_template_result("".join(field.value for field in fields))

    def _frequent_fields_template(self, fields: list[FrequentField]) -> str:
        template_parts = [
            field.value if field.category in {"高频字段", "指定字符"} else f"{{{field.token}}}"
            for field in fields
        ]
        return normalize_template_result("".join(template_parts))

    def _update_frequent_sample(self, refresh_preview: bool = False) -> None:
        fields = self._selected_frequent_fields()
        sample = self._frequent_fields_sample(fields)
        self._set_template_display(sample)
        if refresh_preview:
            self.template_var.set(self._frequent_fields_template(fields) if fields else "")
            self.keep_mode_var.set("none")
            self._refresh_preview()

    def _set_template_display(self, value: str) -> None:
        self.updating_template_display = True
        self.template_display_var.set(value)
        self.updating_template_display = False

    def _on_template_display_changed(self) -> None:
        if self.updating_template_display:
            return
        display_value = self.template_display_var.get().strip()
        if re.search(TEMPLATE_TOKEN_PATTERN, display_value):
            self.template_var.set(display_value)
        elif display_value:
            inferred = infer_template_from_sample(display_value, self._active_custom_regex(), "custom")
            self.template_var.set(inferred or display_value)
        else:
            self.template_var.set("")
        self.keep_mode_var.set("none")
        self._refresh_preview()

    def _toggle_field_option(self, field: FrequentField) -> None:
        key = self._field_option_key(field)
        var = self.field_option_vars.get(key)
        if not var:
            return
        if var.get():
            if key not in self.selected_field_order:
                self.selected_field_order.append(key)
        else:
            self.selected_field_order = [item for item in self.selected_field_order if item != key]
        self._update_frequent_sample(refresh_preview=True)

    def _field_option_label(self, field: FrequentField) -> str:
        if field.category == "指定字符":
            return field.value
        return field.category if field.category != "高频字段" else field.value

    def _grid_field_option(self, field: FrequentField, index: int) -> None:
        key = self._field_option_key(field)
        var = tk.BooleanVar(value=key in self.selected_field_order)
        self.field_option_vars[key] = var
        column_count = 3
        ttk.Checkbutton(
            self.field_options_frame,
            text=self._field_option_label(field),
            variable=var,
            style="Panel.TCheckbutton",
            command=lambda item=field: self._toggle_field_option(item),
        ).grid(row=index // column_count, column=index % column_count, sticky="w", pady=1, padx=(0, 8))

    def _analyze_frequent_fields(self) -> None:
        for child in self.field_options_frame.winfo_children():
            child.destroy()
        if not self.files:
            self.frequent_fields = []
            self.field_option_vars = {}
            for index, field in enumerate(self.manual_field_options):
                self._grid_field_option(field, index)
            self._update_frequent_sample()
            return

        self.frequent_fields = find_frequent_fields(self.files, self._active_custom_regex(), [])
        all_fields = self._merged_field_options()
        valid_keys = {self._field_option_key(field) for field in all_fields}
        self.selected_field_order = [key for key in self.selected_field_order if key in valid_keys]
        self.field_option_vars = {}

        for index, field in enumerate(all_fields):
            self._grid_field_option(field, index)
        self._update_frequent_sample()

    def _auto_apply_detected_template(self) -> None:
        if not self.files:
            return
        self.frequent_fields = find_frequent_fields(self.files, self._active_custom_regex(), [])
        all_fields = self._merged_field_options()
        selected: list[FrequentField] = []
        for token in ("name", "student_id"):
            field = next((item for item in all_fields if item.token == token), None)
            if field:
                selected.append(field)
        if not selected:
            return
        self.selected_field_order = [self._field_option_key(field) for field in selected]
        self.template_var.set(self._frequent_fields_template(selected))
        self._set_template_display(self._frequent_fields_sample(selected))
        self.keep_mode_var.set("none")

    def _merged_field_options(self) -> list[FrequentField]:
        fields = list(self.frequent_fields)
        existing = {self._field_option_label(field) for field in fields}
        for field in self.manual_field_options:
            if self._field_option_label(field) not in existing:
                fields.append(field)
                existing.add(self._field_option_label(field))
        return fields

    def _add_manual_field_option(self) -> None:
        raw = self.fixed_value_var.get().strip()
        if not raw:
            return
        label = sanitize_filename_part(raw)
        if not label:
            return
        field = FrequentField(
            category="指定字符",
            token=label,
            value=label,
            count=0,
            example="指定字符",
        )
        key = self._field_option_key(field)
        if not any(self._field_option_key(item) == key for item in self.manual_field_options):
            self.manual_field_options.append(field)
        self.fixed_value_var.set("")
        self._analyze_frequent_fields()
        var = self.field_option_vars.get(key)
        if var:
            var.set(True)
            self._toggle_field_option(field)

    def _clear_files(self) -> None:
        self.files = []
        self.frequent_fields = []
        self.selected_field_order = []
        self.field_option_vars = {}
        if hasattr(self, "field_options_frame"):
            for child in self.field_options_frame.winfo_children():
                child.destroy()
        self._refresh_preview()

    def _apply_changes(self) -> None:
        self._save_settings_from_state()
        self._refresh_preview()

    def _open_supplement_dialog(self) -> None:
        dialog = tk.Toplevel(self)
        dialog.title("信息补充")
        dialog.geometry("720x520")
        dialog.minsize(560, 420)
        dialog.transient(self)
        dialog.grab_set()
        dialog.columnconfigure(0, weight=1)
        dialog.rowconfigure(1, weight=1)

        ttk.Label(
            dialog,
            text="粘贴任意格式的信息，保存并使用后才会参与预览和重命名。",
            padding=(12, 10, 12, 4),
        ).grid(row=0, column=0, sticky="ew")

        text_box = tk.Text(dialog, wrap="word", undo=True)
        text_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
        text_box.insert("1.0", self.supplement_text_value)

        parsed_label = ttk.Label(dialog, text="", padding=(12, 0, 12, 8))
        parsed_label.grid(row=2, column=0, sticky="ew")

        buttons = ttk.Frame(dialog, padding=(12, 0, 12, 12))
        buttons.grid(row=3, column=0, sticky="ew")
        buttons.columnconfigure(0, weight=1)

        def current_text() -> str:
            return text_box.get("1.0", tk.END).strip()

        def update_parsed_label() -> None:
            count = len(
                parse_supplemental_records(
                    current_text(),
                    self._active_custom_regex(),
                    "custom",
                )
            )
            parsed_label.config(text=f"当前可提纯 {count} 条补充信息")

        def save(enabled: bool) -> None:
            self.supplement_text_value = current_text()
            self.supplement_enabled = enabled and bool(self.supplement_text_value)
            self._update_supplement_status()
            self._save_settings_from_state()
            self._refresh_preview()
            dialog.destroy()

        def clear_and_disable() -> None:
            self.supplement_text_value = ""
            self.supplement_enabled = False
            self._update_supplement_status()
            self._save_settings_from_state()
            self._refresh_preview()
            dialog.destroy()

        ttk.Button(buttons, text="保存并使用", command=lambda: save(True)).grid(row=0, column=1, padx=(0, 8))
        ttk.Button(buttons, text="仅保存不使用", command=lambda: save(False)).grid(row=0, column=2, padx=(0, 8))
        ttk.Button(buttons, text="清空并停用", command=clear_and_disable).grid(row=0, column=3, padx=(0, 8))
        ttk.Button(buttons, text="取消", command=dialog.destroy).grid(row=0, column=4)

        text_box.bind("<KeyRelease>", lambda _event: update_parsed_label())
        update_parsed_label()
        text_box.focus_set()

    def _update_supplement_status(self) -> None:
        if not self.supplement_enabled:
            self.supplement_status_var.set("信息补充：未启用")
            return
        count = len(
            parse_supplemental_records(
                self.supplement_text_value,
                self._active_custom_regex(),
                "custom",
            )
        )
        self.supplement_status_var.set(f"信息补充：已启用 {count} 条")

    def _active_custom_regex(self) -> str:
        return ""

    def _supplemental_records(self) -> list[SupplementalRecord]:
        if not self.supplement_enabled:
            return []
        return parse_supplemental_records(
            self.supplement_text_value,
            self._active_custom_regex(),
            "custom",
        )

    def _refresh_preview(self) -> None:
        self.previews = make_preview(
            self.files,
            prefix=self.prefix_var.get(),
            suffix=self.suffix_var.get(),
            delete_chars=self.delete_var.get(),
            keep_mode=self.keep_mode_var.get(),
            template=self.template_var.get(),
            custom_regex=self._active_custom_regex(),
            custom_template=self.applied_custom_template,
            custom_field_name="custom",
            ignored_fields=[],
            supplemental_records=self._supplemental_records(),
        )
        self.count_label.config(text=f"已选择 {len(self.files)} 个项目")
        for item in self.tree.get_children():
            self.tree.delete(item)
        for index, preview in enumerate(self.previews):
            self.tree.insert(
                "",
                tk.END,
                iid=str(index),
                tags=(self._preview_tag(preview),),
                values=(
                    item_type_label(preview.source),
                    preview.source.name,
                    preview.target.name if preview.target else "",
                    preview.status,
                    preview.extracted.name,
                    preview.extracted.phone,
                    preview.extracted.student_id,
                ),
            )
        self._analyze_frequent_fields()

    def _preview_tag(self, preview: RenamePreview) -> str:
        if preview.target is None or preview.status.startswith("无法"):
            return "error"
        if "；" in preview.status or preview.status.startswith("信息不足"):
            return "warn"
        if preview.status.startswith("可重命名") or preview.status.startswith("自动加序号避免重复"):
            return "ready"
        return "same"

    def _rename_files(self) -> None:
        ready = [
            preview
            for preview in self.previews
            if preview.target
            and preview.target != preview.source
            and (preview.status.startswith("可重命名") or preview.status.startswith("自动加序号避免重复"))
        ]
        if not ready:
            messagebox.showinfo("没有可执行项", "当前预览中没有可以重命名的文件。")
            return

        if not messagebox.askyesno("确认重命名", f"即将重命名 {len(ready)} 个文件，是否继续？"):
            return

        errors: list[str] = []
        staged: list[tuple[Path, Path, Path]] = []
        successful_pairs: list[tuple[Path, Path]] = []

        for preview in ready:
            assert preview.target is not None
            temp_path = preview.source.with_name(
                f".__rename_tmp_{uuid.uuid4().hex}_{preview.source.name}"
            )
            try:
                os.rename(preview.source, temp_path)
                staged.append((temp_path, preview.target, preview.source))
            except OSError as exc:
                errors.append(f"{preview.source.name}：创建临时文件名失败，{exc}")

        for temp_path, target_path, original_path in staged:
            try:
                os.rename(temp_path, target_path)
                successful_pairs.append((original_path, target_path))
            except OSError as exc:
                errors.append(f"{original_path.name}：重命名失败，{exc}")
                try:
                    os.rename(temp_path, original_path)
                except OSError as rollback_exc:
                    errors.append(f"{original_path.name}：恢复原文件名失败，{rollback_exc}")

        current_files: list[Path] = []
        seen_files: set[Path] = set()
        for preview in self.previews:
            current_path = preview.target if preview.target and preview.target.exists() else preview.source
            if current_path.exists() and current_path not in seen_files:
                current_files.append(current_path)
                seen_files.add(current_path)
        self.files = current_files
        if successful_pairs:
            self.rename_history = successful_pairs
        self._refresh_preview()

        if errors:
            messagebox.showwarning("部分失败", "\n".join(errors[:10]))
        else:
            messagebox.showinfo("完成", f"已成功重命名 {len(ready)} 个文件。")

    def _restore_last_rename(self) -> None:
        if not self.rename_history:
            messagebox.showinfo("没有可还原记录", "当前没有可还原的批量重命名记录。")
            return

        restorable = [
            (old_path, new_path)
            for old_path, new_path in self.rename_history
            if new_path.exists() and not old_path.exists()
        ]
        if not restorable:
            messagebox.showinfo("无法还原", "上一次重命名记录中的文件已不存在，或原文件名已被占用。")
            return

        if not messagebox.askyesno("确认还原", f"即将还原 {len(restorable)} 个项目，是否继续？"):
            return

        errors: list[str] = []
        staged: list[tuple[Path, Path, Path]] = []
        for old_path, new_path in restorable:
            temp_path = new_path.with_name(f".__restore_tmp_{uuid.uuid4().hex}_{new_path.name}")
            try:
                os.rename(new_path, temp_path)
                staged.append((temp_path, old_path, new_path))
            except OSError as exc:
                errors.append(f"{new_path.name}：创建临时文件名失败，{exc}")

        restored_files: list[Path] = []
        for temp_path, old_path, new_path in staged:
            try:
                os.rename(temp_path, old_path)
                restored_files.append(old_path)
            except OSError as exc:
                errors.append(f"{new_path.name}：还原失败，{exc}")
                try:
                    os.rename(temp_path, new_path)
                except OSError as rollback_exc:
                    errors.append(f"{new_path.name}：恢复到重命名后状态失败，{rollback_exc}")

        if restored_files:
            self.files = restored_files
            self.rename_history = []
        self._refresh_preview()

        if errors:
            messagebox.showwarning("部分失败", "\n".join(errors[:10]))
        else:
            messagebox.showinfo("完成", f"已成功还原 {len(restored_files)} 个项目。")


def main() -> None:
    app = BatchRenamerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
