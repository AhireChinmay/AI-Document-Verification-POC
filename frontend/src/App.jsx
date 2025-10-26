import React, { useEffect, useMemo, useState } from "react";
import axios from "axios";
import { CheckCircleIcon, XCircleIcon, ArrowPathIcon } from "@heroicons/react/24/solid";
import Badge from "./components/Badge.jsx";
import RuleRow from "./components/RuleRow.jsx";

const API_BASE = "http://localhost:8000"; // same origin when served by FastAPI static; use "http://localhost:8000" in dev if needed

const personIds = Array.from({ length: 10 }, (_, i) => `P${String(i + 1).padStart(3, "0")}`);

function Section({ title, children, right }) {
  return (
    <div className="bg-white rounded-xl shadow-sm ring-1 ring-slate-200">
      <div className="flex items-center justify-between px-5 py-3 border-b">
        <h2 className="text-base font-semibold text-slate-800">{title}</h2>
        {right}
      </div>
      <div className="p-5">{children}</div>
    </div>
  );
}

function DocCard({ title, data }) {
  const e = data?.extracted || {};
  const rows = [
    ["Full name", e.full_name],
    ["Father's name", e.fathers_name],
    ["DOB", e.date_of_birth],
    ["Address", e.address],
    ["Phone", e.phone_number],
    ["Email", e.email],
    ["Aadhaar", e.aadhaar],
    ["PAN", e.pan],
    ["Employee ID", e.employee_id],
    ["Account No.", e.account_number]
  ];
  return (
    <div className="bg-white rounded-lg ring-1 ring-slate-200 p-4">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
        <Badge label={data?.type || "document"} />
      </div>
      <dl className="grid grid-cols-2 gap-x-6 gap-y-2">
        {rows.map(([k, v]) => (
          <div key={k} className="col-span-1">
            <dt className="text-xs text-slate-500">{k}</dt>
            <dd className="text-sm text-slate-800 truncate" title={v || "-"}>
              {v || "-"}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export default function App() {
  const [personId, setPersonId] = useState("P001");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [ocrList, setOcrList] = useState([]);
  const [ocrText, setOcrText] = useState("");
  const [error, setError] = useState("");

  const fetchPerson = async (pid) => {
    setLoading(true);
    setError("");
    setOcrList([]);
    setOcrText("");
    try {
      const res = await axios.post(`${API_BASE}/api/process_person/${pid}`);
      setData(res.data);
      const ocr = await axios.get(`${API_BASE}/api/ocr_dump_list/${pid}`);
      setOcrList(ocr.data || []);
    } catch (e) {
      setError(e?.response?.data?.detail || e.message);
    } finally {
      setLoading(false);
    }
  };

  const overall = data?.overall_status || "-";
  const resultIcon =
    overall === "VERIFIED" ? (
      <CheckCircleIcon className="w-6 h-6 text-success" />
    ) : (
      <XCircleIcon className="w-6 h-6 text-fail" />
    );

  const ruleRows = useMemo(() => {
    if (!data?.verification_results) return [];
    const vr = data.verification_results;
    return [
      ["Name match (all docs)", vr.rule_1_name_match?.status],
      ["DOB match (all docs)", vr.rule_2_dob_match?.status],
      ["Address pincode match (all docs)", vr.rule_3_address_match?.status],
      ["Phone match (GovID vs Bank)", vr.rule_4_phone_match?.status],
      ["Father name match (GovID vs Employment)", vr.rule_5_father_name_match?.status],
      ["PAN format (Employment only)", vr.rule_6_pan_format?.status],
      ["Aadhaar format (GovID only)", vr.rule_7_aadhaar_format?.status],
    ];
  }, [data]);

  const docs = data?.extracted_data || {};

  const handleOcrSelect = async (name) => {
    setOcrText("");
    try {
      // name is like "P003_government_id.txt" from list endpoint
      const stub = name.replace(/\.txt$/i, "");
      const res = await axios.get(`${API_BASE}/api/ocr_dump/${personId}/${stub}`, {
        responseType: "text"
      });
      setOcrText(res.data);
    } catch (e) {
      setOcrText(`Failed to fetch OCR text: ${e.message}`);
    }
  };

  useEffect(() => {
    // initial load for convenience
    fetchPerson(personId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-6 py-8 space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-ink">Document Verification</h1>
          <p className="text-sm text-slate-500">Process P001–P010 and review OCR/LLM outputs.</p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-sm text-slate-600">Overall</span>
          {resultIcon}
          <Badge label={overall} type={overall} />
        </div>
      </header>

      <Section
        title="Controls"
        right={
          <button
            onClick={() => fetchPerson(personId)}
            disabled={loading}
            className="inline-flex items-center gap-2 px-3 py-1.5 rounded-md bg-indigo-600 text-white text-sm hover:bg-indigo-700 disabled:opacity-50"
          >
            <ArrowPathIcon className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            {loading ? "Processing..." : "Process"}
          </button>
        }
      >
        <div className="flex flex-wrap items-center gap-3">
          <input
            className="px-3 py-2 rounded-md border border-slate-300 text-sm"
            value={personId}
            onChange={(e) => setPersonId(e.target.value.trim())}
            placeholder="P001"
          />
          <div className="flex flex-wrap gap-2">
            {personIds.map((pid) => (
              <button
                key={pid}
                onClick={() => {
                  setPersonId(pid);
                  fetchPerson(pid);
                }}
                className={`px-2.5 py-1.5 rounded-md text-sm border ${
                  personId === pid ? "bg-slate-900 text-white border-slate-900" : "bg-white text-slate-800 border-slate-300"
                }`}
              >
                {pid}
              </button>
            ))}
          </div>
          {error && <div className="text-sm text-red-600">{error}</div>}
        </div>
      </Section>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <DocCard title="Government ID" data={docs.government_id} />
        <DocCard title="Bank Statement" data={docs.bank_statement} />
        <DocCard title="Employment Letter" data={docs.employment_letter} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Section title="Verification Rules">
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="text-xs uppercase text-slate-500 border-b">
                  <th className="px-3 py-2">Rule</th>
                  <th className="px-3 py-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {ruleRows.map(([name, status]) => (
                  <RuleRow key={name} name={name} status={status || "-"} />
                ))}
              </tbody>
            </table>
          </div>
        </Section>

        <Section
          title="OCR Preview"
          right={
            <select
              onChange={(e) => handleOcrSelect(e.target.value)}
              className="px-3 py-1.5 rounded-md border border-slate-300 text-sm"
              defaultValue=""
            >
              <option value="" disabled>
                Select OCR file
              </option>
              {ocrList.map((x) => (
                <option key={x.name} value={x.name}>
                  {x.name}
                </option>
              ))}
            </select>
          }
        >
          <pre className="whitespace-pre-wrap text-sm text-slate-800 bg-slate-50 rounded-md p-3 border border-slate-200 max-h-96 overflow-auto">
            {ocrText || "Select a file to preview OCR text."}
          </pre>
        </Section>
      </div>
    </div>
  );
}
