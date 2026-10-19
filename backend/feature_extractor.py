"""
Canonical 54-Feature Extractor for Python and Java source code.
Extracted deterministically using native AST parsing and lexical analysis.
Strictly compliant with ISSRE 2025 research specifications.
"""

import ast
import re
import math
import io
import tokenize
from typing import Dict, Any, List

# Regex patterns for Security API & Sink detection in Python
RE_PY_SECRET = re.compile(
    r'(?i)(?:api[_-]?(?:key|secret)|secret[_-]?(?:key)?|token|password|auth[_-]?key|private[_-]?key|credentials?)\s*=\s*[\'"][^\'"]{8,}[\'"]'
)
RE_PY_SANITIZE = re.compile(
    r'(?i)(?:escape|quote|sanitize|clean|urlencode|html\.escape|re\.escape|secure_filename)'
)
RE_PY_UNTRUSTED = re.compile(
    r'(?i)(?:request\.(?:args|form|values|json|data|GET|POST)|sys\.argv|input\(|os\.environ)'
)
RE_PY_SUBPROCESS = re.compile(
    r'(?i)(?:subprocess\.(?:call|run|Popen|check_output)|os\.(?:system|popen|exec))'
)
RE_PY_DB_SQL = re.compile(
    r'(?i)(?:execute\s*\(|cursor\s*\(|select\s+.*from|insert\s+into|delete\s+from|update\s+.*set)'
)
RE_PY_CRYPTO = re.compile(
    r'(?i)(?:hashlib|cryptography|AES|DES|RSA|Cipher|hmac|md5|sha1|sha256)'
)
RE_PY_DESERIALIZE = re.compile(
    r'(?i)(?:pickle\.(?:loads?|Unpickler)|yaml\.(?:load|unsafe_load)|marshal\.loads?)'
)
RE_PY_DANGEROUS = re.compile(
    r'(?i)(?:eval\(|exec\(|__import__\(|compile\()'
)

# Java regex patterns
RE_JAVA_SECRET = re.compile(
    r'(?i)(?:api[_-]?key|secret|password|token)\s*=\s*"[^"]{8,}"'
)
RE_JAVA_SUBPROCESS = re.compile(
    r'(?i)(?:Runtime\.getRuntime\(\)\.exec|ProcessBuilder)'
)
RE_JAVA_SQL = re.compile(
    r'(?i)(?:executeQuery|executeUpdate|Statement|PreparedStatement|select\s+.*from)'
)
RE_JAVA_DESERIALIZE = re.compile(
    r'(?i)(?:ObjectInputStream\.readObject|XMLDecoder)'
)
RE_JAVA_UNTRUSTED = re.compile(
    r'(?i)(?:HttpServletRequest|getParameter|getHeader|Scanner|System\.in)'
)


class CodeFeatureExtractor:
    @staticmethod
    def extract_python(code: str) -> Dict[str, Any]:
        feat: Dict[str, Any] = {}
        s = code if isinstance(code, str) else ""
        lines = s.splitlines()
        loc_tot = len(lines)
        loc_blank = sum(1 for l in lines if not l.strip())
        loc_comm = sum(1 for l in lines if l.strip().startswith("#"))
        loc_log = max(1, loc_tot - loc_blank - loc_comm)

        feat["loc_total"] = loc_tot
        feat["loc_logical"] = loc_log
        feat["loc_blank"] = loc_blank
        feat["loc_comments"] = loc_comm
        feat["comment_ratio"] = round(loc_comm / max(1, loc_tot), 4)

        lengths = [len(l) for l in lines] if lines else [0]
        feat["line_len_avg"] = round(sum(lengths) / max(1, loc_tot), 2)
        feat["line_len_max"] = max(lengths) if lengths else 0

        n_params, n_rets, n_branch, n_loops = 0, 0, 0, 0
        n_try, n_raise, n_classes, n_inners = 0, 0, 0, 0
        max_depth, suppressed_exc, sec_file_io = 0, 0, 0

        try:
            tree = ast.parse(s)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    n_params += len(node.args.args)
                elif isinstance(node, ast.Return):
                    n_rets += 1
                elif isinstance(node, (ast.If, ast.IfExp)):
                    n_branch += 1
                elif isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
                    n_loops += 1
                elif isinstance(node, ast.Try):
                    n_try += 1
                    for h in node.handlers:
                        if len(h.body) == 1 and isinstance(h.body[0], ast.Pass):
                            suppressed_exc = 1
                elif isinstance(node, ast.Raise):
                    n_raise += 1
                elif isinstance(node, ast.ClassDef):
                    n_classes += 1
                elif isinstance(node, ast.Lambda):
                    n_inners += 1
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id in {"open", "file"}:
                        sec_file_io += 1

            def walk_depth(n, d=0):
                nonlocal max_depth
                if isinstance(n, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                    d += 1
                    if d > max_depth:
                        max_depth = d
                for c in ast.iter_child_nodes(n):
                    walk_depth(c, d)

            walk_depth(tree)
        except SyntaxError:
            # Fallback for partial/snippet code
            n_branch = len(re.findall(r'\b(if|elif)\b', s))
            n_loops = len(re.findall(r'\b(for|while)\b', s))
            n_rets = len(re.findall(r'\breturn\b', s))
            n_try = len(re.findall(r'\btry\b', s))
            max_depth = 1 if n_branch or n_loops else 0

        feat["num_params"] = n_params
        feat["num_returns"] = n_rets
        feat["num_branches"] = n_branch
        feat["num_loops"] = n_loops
        feat["max_nesting_depth"] = max_depth
        feat["num_try_except"] = n_try
        feat["num_raise_throw"] = n_raise
        feat["num_classes_def"] = n_classes
        feat["num_inner_funcs"] = n_inners

        feat["cyclomatic_complexity"] = 1 + n_branch + n_loops
        feat["conditional_density"] = round(n_branch / loc_log, 4)
        feat["loop_density"] = round(n_loops / loc_log, 4)
        feat["exception_density"] = round(n_try / loc_log, 4)
        feat["control_flow_density"] = round((n_branch + n_loops) / loc_log, 4)
        feat["cognitive_complexity"] = n_branch + n_loops + (max_depth * 2)

        toks: List[str] = []
        ids: List[str] = []
        kw_cnt = op_cnt = lit_s = lit_n = 0
        try:
            for tok in tokenize.tokenize(io.BytesIO(s.encode('utf-8')).readline):
                if tok.type in {tokenize.ENCODING, tokenize.ENDMARKER, tokenize.NL, tokenize.NEWLINE}:
                    continue
                toks.append(tok.string)
                if tok.type == tokenize.NAME:
                    if tok.string in tokenize.keyword.kwlist:
                        kw_cnt += 1
                    else:
                        ids.append(tok.string)
                elif tok.type == tokenize.OP:
                    op_cnt += 1
                elif tok.type == tokenize.STRING:
                    lit_s += 1
                elif tok.type == tokenize.NUMBER:
                    lit_n += 1
        except Exception:
            toks = re.findall(r'\w+|[^\w\s]', s)
            ids = re.findall(r'\b[A-Za-z_]\w*\b', s)

        n_toks = max(1, len(toks))
        u_toks = len(set(toks))
        n_ids = max(1, len(ids))
        u_ids = len(set(ids))

        feat["token_count_total"] = n_toks
        feat["token_count_unique"] = u_toks
        feat["token_vocab_diversity"] = round(u_toks / n_toks, 4)
        feat["token_len_avg"] = round(sum(len(t) for t in toks) / n_toks if toks else 0.0, 2)
        feat["id_count_total"] = len(ids)
        feat["id_count_unique"] = u_ids
        feat["id_diversity"] = round(u_ids / n_ids, 4)
        feat["keyword_count"] = kw_cnt
        feat["operator_count"] = op_cnt
        feat["literal_count_total"] = lit_s + lit_n
        feat["literal_string_count"] = lit_s
        feat["literal_numeric_count"] = lit_n

        if toks:
            freq: Dict[str, int] = {}
            for t in toks:
                freq[t] = freq.get(t, 0) + 1
            feat["token_shannon_entropy"] = round(-sum((c / n_toks) * math.log2(c / n_toks) for c in freq.values()), 4)
        else:
            feat["token_shannon_entropy"] = 0.0

        if n_toks >= 6:
            tg = [tuple(toks[i:i+3]) for i in range(len(toks)-2)]
            feat["repeated_token_ratio"] = round(1.0 - (len(set(tg)) / max(1, len(tg))), 4)
        else:
            feat["repeated_token_ratio"] = 0.0

        eta_1 = max(1, kw_cnt + op_cnt)
        eta_2 = max(1, u_ids + lit_s + lit_n)
        N_val = max(1, (kw_cnt + op_cnt) + (len(ids) + lit_s + lit_n))
        feat["halstead_volume"] = round(N_val * math.log2(max(2, eta_1 + eta_2)), 2)
        feat["halstead_difficulty"] = round((eta_1 / 2.0) * ((len(ids) + lit_s + lit_n) / eta_2), 2)

        sec_sub = len(RE_PY_SUBPROCESS.findall(s))
        sec_sql = len(RE_PY_DB_SQL.findall(s))
        sec_net = len(re.findall(r'(?i)\b(requests|urllib|socket|http\.client|aiohttp)\b', s))
        sec_deser = len(RE_PY_DESERIALIZE.findall(s))
        sec_crypt = len(RE_PY_CRYPTO.findall(s))
        sec_auth = len(re.findall(r'(?i)\b(auth|jwt|bearer|credential|login|session)\b', s))
        sec_untrust = len(RE_PY_UNTRUSTED.findall(s))
        sec_dang = len(RE_PY_DANGEROUS.findall(s))
        sec_secr = 1 if RE_PY_SECRET.search(s) else 0
        sec_val = 1 if re.search(r'\b(assert|isinstance|issubclass|hasattr|type\(|len\()\b', s) else 0
        sec_san = 1 if RE_PY_SANITIZE.search(s) else 0

        tot_sec_apis = (sec_sub + sec_sql + sec_net + sec_deser + sec_crypt + sec_auth + sec_untrust + sec_dang)
        feat["sec_subprocess_count"] = sec_sub
        feat["sec_file_io_count"] = sec_file_io
        feat["sec_db_sql_count"] = sec_sql
        feat["sec_network_count"] = sec_net
        feat["sec_deserialization_count"] = sec_deser
        feat["sec_crypto_count"] = sec_crypt
        feat["sec_auth_token_count"] = sec_auth
        feat["sec_untrusted_input_count"] = sec_untrust
        feat["sec_dangerous_api_count"] = sec_dang
        feat["sec_api_density"] = round(tot_sec_apis / loc_log, 4)
        feat["sec_hardcoded_secret_flag"] = sec_secr
        feat["sec_input_validation_flag"] = sec_val
        feat["sec_sanitization_encoding_flag"] = sec_san
        feat["sec_sensitive_sink_count"] = sec_sub + sec_sql + sec_deser + sec_dang
        feat["sec_input_to_sink_heuristic"] = 1 if (sec_untrust > 0 and (sec_sub + sec_sql + sec_deser + sec_dang) > 0 and not sec_san) else 0
        feat["sec_suppressed_exceptions_flag"] = suppressed_exc

        return feat

    @staticmethod
    def extract_java(code: str) -> Dict[str, Any]:
        # Java feature extractor (regex + syntactic analysis)
        feat: Dict[str, Any] = {}
        s = code if isinstance(code, str) else ""
        lines = s.splitlines()
        loc_tot = len(lines)
        loc_blank = sum(1 for l in lines if not l.strip())
        loc_comm = sum(1 for l in lines if l.strip().startswith("//") or l.strip().startswith("/*") or l.strip().startswith("*"))
        loc_log = max(1, loc_tot - loc_blank - loc_comm)

        feat["loc_total"] = loc_tot
        feat["loc_logical"] = loc_log
        feat["loc_blank"] = loc_blank
        feat["loc_comments"] = loc_comm
        feat["comment_ratio"] = round(loc_comm / max(1, loc_tot), 4)

        lengths = [len(l) for l in lines] if lines else [0]
        feat["line_len_avg"] = round(sum(lengths) / max(1, loc_tot), 2)
        feat["line_len_max"] = max(lengths) if lengths else 0

        n_branch = len(re.findall(r'\b(if|else\s+if|switch|case|\?)\b', s))
        n_loops = len(re.findall(r'\b(for|while|do)\b', s))
        n_rets = len(re.findall(r'\breturn\b', s))
        n_try = len(re.findall(r'\btry\b', s))
        n_throw = len(re.findall(r'\bthrow\b', s))
        n_classes = len(re.findall(r'\b(class|interface|enum)\b', s))
        n_params = len(re.findall(r'\b(int|String|boolean|float|double|Object|List|Map|Set)\s+[A-Za-z_]\w*', s))

        suppressed_exc = 1 if re.search(r'catch\s*\([^\)]+\)\s*\{\s*\}', s) else 0
        max_depth = min(6, (n_branch + n_loops) // 2 + 1 if (n_branch + n_loops) > 0 else 0)

        feat["num_params"] = n_params
        feat["num_returns"] = n_rets
        feat["num_branches"] = n_branch
        feat["num_loops"] = n_loops
        feat["max_nesting_depth"] = max_depth
        feat["num_try_except"] = n_try
        feat["num_raise_throw"] = n_throw
        feat["num_classes_def"] = n_classes
        feat["num_inner_funcs"] = 0

        feat["cyclomatic_complexity"] = 1 + n_branch + n_loops
        feat["conditional_density"] = round(n_branch / loc_log, 4)
        feat["loop_density"] = round(n_loops / loc_log, 4)
        feat["exception_density"] = round(n_try / loc_log, 4)
        feat["control_flow_density"] = round((n_branch + n_loops) / loc_log, 4)
        feat["cognitive_complexity"] = n_branch + n_loops + (max_depth * 2)

        toks = re.findall(r'\w+|[^\w\s]', s)
        ids = re.findall(r'\b[A-Za-z_]\w*\b', s)
        n_toks = max(1, len(toks))
        u_toks = len(set(toks))
        n_ids = max(1, len(ids))
        u_ids = len(set(ids))

        feat["token_count_total"] = n_toks
        feat["token_count_unique"] = u_toks
        feat["token_vocab_diversity"] = round(u_toks / n_toks, 4)
        feat["token_len_avg"] = round(sum(len(t) for t in toks) / n_toks if toks else 0.0, 2)
        feat["id_count_total"] = len(ids)
        feat["id_count_unique"] = u_ids
        feat["id_diversity"] = round(u_ids / n_ids, 4)
        feat["keyword_count"] = len(re.findall(r'\b(public|private|protected|static|final|class|void|int|new|return)\b', s))
        feat["operator_count"] = len(re.findall(r'[\+\-\*/%=&|!<>?:~^]', s))
        feat["literal_count_total"] = len(re.findall(r'"[^"]*"|\b\d+\b', s))
        feat["literal_string_count"] = len(re.findall(r'"[^"]*"', s))
        feat["literal_numeric_count"] = len(re.findall(r'\b\d+\b', s))

        if toks:
            freq: Dict[str, int] = {}
            for t in toks:
                freq[t] = freq.get(t, 0) + 1
            feat["token_shannon_entropy"] = round(-sum((c / n_toks) * math.log2(c / n_toks) for c in freq.values()), 4)
        else:
            feat["token_shannon_entropy"] = 0.0

        if n_toks >= 6:
            tg = [tuple(toks[i:i+3]) for i in range(len(toks)-2)]
            feat["repeated_token_ratio"] = round(1.0 - (len(set(tg)) / max(1, len(tg))), 4)
        else:
            feat["repeated_token_ratio"] = 0.0

        eta_1 = max(1, feat["keyword_count"] + feat["operator_count"])
        eta_2 = max(1, u_ids + feat["literal_count_total"])
        N_val = max(1, eta_1 + len(ids) + feat["literal_count_total"])
        feat["halstead_volume"] = round(N_val * math.log2(max(2, eta_1 + eta_2)), 2)
        feat["halstead_difficulty"] = round((eta_1 / 2.0) * ((len(ids) + feat["literal_count_total"]) / eta_2), 2)

        sec_sub = len(RE_JAVA_SUBPROCESS.findall(s))
        sec_sql = len(RE_JAVA_SQL.findall(s))
        sec_net = len(re.findall(r'(?i)\b(Socket|HttpURLConnection|HttpClient|URL)\b', s))
        sec_deser = len(RE_JAVA_DESERIALIZE.findall(s))
        sec_crypt = len(re.findall(r'(?i)\b(MessageDigest|Cipher|KeyGenerator|SecretKey)\b', s))
        sec_auth = len(re.findall(r'(?i)\b(SecurityContext|Authentication|Principal)\b', s))
        sec_untrust = len(RE_JAVA_UNTRUSTED.findall(s))
        sec_dang = len(re.findall(r'(?i)\b(Class\.forName|getMethod|invoke)\b', s))
        sec_secr = 1 if RE_JAVA_SECRET.search(s) else 0
        sec_val = 1 if re.search(r'\b(Objects\.requireNonNull|if\s*\([^)]*==\s*null)\b', s) else 0
        sec_san = 1 if re.search(r'(?i)\b(sanitize|clean|escape|encode|whitelist)\b', s) else 0

        tot_sec_apis = (sec_sub + sec_sql + sec_net + sec_deser + sec_crypt + sec_auth + sec_untrust + sec_dang)
        feat["sec_subprocess_count"] = sec_sub
        feat["sec_file_io_count"] = len(re.findall(r'\b(FileInputStream|FileOutputStream|FileReader|FileWriter|Files\.)\b', s))
        feat["sec_db_sql_count"] = sec_sql
        feat["sec_network_count"] = sec_net
        feat["sec_deserialization_count"] = sec_deser
        feat["sec_crypto_count"] = sec_crypt
        feat["sec_auth_token_count"] = sec_auth
        feat["sec_untrusted_input_count"] = sec_untrust
        feat["sec_dangerous_api_count"] = sec_dang
        feat["sec_api_density"] = round(tot_sec_apis / loc_log, 4)
        feat["sec_hardcoded_secret_flag"] = sec_secr
        feat["sec_input_validation_flag"] = sec_val
        feat["sec_sanitization_encoding_flag"] = sec_san
        feat["sec_sensitive_sink_count"] = sec_sub + sec_sql + sec_deser + sec_dang
        feat["sec_input_to_sink_heuristic"] = 1 if (sec_untrust > 0 and (sec_sub + sec_sql + sec_deser + sec_dang) > 0 and not sec_san) else 0
        feat["sec_suppressed_exceptions_flag"] = suppressed_exc

        return feat

    @classmethod
    def extract(cls, code: str, language: str = "python") -> Dict[str, Any]:
        if language.lower() == "java":
            return cls.extract_java(code)
        return cls.extract_python(code)
