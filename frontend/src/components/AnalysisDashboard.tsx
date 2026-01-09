"use client";

import { useState } from "react";
import axios from "axios";
import { motion } from "framer-motion";
import UploadZone from "./UploadZone";
import { ShieldCheck, ShieldAlert, FileText, Activity } from "lucide-react";
import { cn } from "@/lib/utils";

interface AnalysisResult {
    credibility_score: number;
    classification: string;
    explanation: string;
    heatmaps: string[];
    legal_report_url: string;
    breakdown: any;
    metadata_anomalies: string[];
}

export default function AnalysisDashboard() {
    const [file, setFile] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<AnalysisResult | null>(null);
    const [error, setError] = useState<string | null>(null);

    const handleFileSelect = (selectedFile: File) => {
        setFile(selectedFile);
        analyzeFile(selectedFile);
    };

    const analyzeFile = async (fileToAnalyze: File) => {
        setLoading(true);
        setError(null);
        setResult(null);

        const formData = new FormData();
        formData.append("file", fileToAnalyze);

        try {
            const response = await axios.post("http://127.0.0.1:8001/analyze", formData, {
                headers: { "Content-Type": "multipart/form-data" },
            });
            setResult(response.data);
        } catch (err: any) {
            console.error(err);
            setError("Analysis failed. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-slate-950 text-slate-100 p-8">
            <header className="max-w-6xl mx-auto mb-12 flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center shadow-lg shadow-blue-500/20">
                        <ShieldCheck className="text-white" />
                    </div>
                    <div>
                        <h1 className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-400">
                            M-GACE
                        </h1>
                        <p className="text-slate-500 text-xs tracking-wider">MEDIA CREDIBILITY ENGINE</p>
                    </div>
                </div>
            </header>

            <main className="max-w-4xl mx-auto">
                {!file && !loading && (
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                    >
                        <div className="text-center mb-10">
                            <h2 className="text-4xl font-bold mb-4">Verify Digital Content Integrity</h2>
                            <p className="text-slate-400 max-w-xl mx-auto">
                                Advanced AI forensics for deepfake detection and media authentication.
                                Upload images, videos, or audio for instant analysis.
                            </p>
                        </div>
                        <UploadZone onFileSelect={handleFileSelect} />
                    </motion.div>
                )}

                {loading && (
                    <div className="flex flex-col items-center justify-center py-20 space-y-6">
                        <motion.div
                            animate={{ rotate: 360 }}
                            transition={{ repeat: Infinity, duration: 2, ease: "linear" }}
                            className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full"
                        />
                        <p className="text-lg font-medium text-slate-300 animate-pulse">Running Forensic Analysis...</p>
                        <div className="text-xs text-slate-500 space-y-1 text-center">
                            <p>Checking Metadata...</p>
                            <p>Scanning for Deepfake Artifacts...</p>
                            <p>Generating Legal Report...</p>
                        </div>
                    </div>
                )}

                {result && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="space-y-8"
                    >
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            {/* Score Card */}
                            <div className={cn(
                                "p-6 rounded-2xl border bg-slate-900/50 backdrop-blur-md flex flex-col items-center justify-center text-center",
                                result.credibility_score < 50 ? "border-red-500/50 shadow-red-500/20 shadow-lg" :
                                    result.credibility_score < 80 ? "border-orange-500/50 shadow-orange-500/20 shadow-lg" :
                                        "border-green-500/50 shadow-green-500/20 shadow-lg"
                            )}>
                                <h3 className="text-slate-400 text-sm font-medium uppercase tracking-wider mb-2">Credibility Score</h3>
                                <div className="text-xs text-slate-500 mb-1">(100 = Authentic, 0 = Fake)</div>
                                <div className={cn(
                                    "text-6xl font-black",
                                    result.credibility_score < 50 ? "text-red-400" :
                                        result.credibility_score < 80 ? "text-orange-400" :
                                            "text-green-400"
                                )}>
                                    {result.credibility_score}
                                </div>
                                <div className={cn(
                                    "mt-2 px-3 py-1 rounded-full text-xs font-bold uppercase",
                                    result.credibility_score < 50 ? "bg-red-500/20 text-red-300" :
                                        result.credibility_score < 80 ? "bg-orange-500/20 text-orange-300" :
                                            "bg-green-500/20 text-green-300"
                                )}>
                                    {result.classification}
                                </div>
                            </div>

                            {/* Breakdown */}
                            <div className="md:col-span-2 p-6 rounded-2xl border border-slate-800 bg-slate-900/50 backdrop-blur-md">
                                <h3 className="text-slate-400 text-sm font-medium uppercase tracking-wider mb-4 flex items-center gap-2">
                                    <Activity className="w-4 h-4" /> Analysis Breakdown
                                </h3>
                                <p className="text-slate-300 leading-relaxed text-sm">
                                    {result.explanation}
                                </p>

                                {result.metadata_anomalies.length > 0 && (
                                    <div className="mt-4 p-3 bg-red-900/20 border border-red-900/50 rounded-lg">
                                        <h4 className="text-red-400 text-xs font-bold uppercase mb-2 flex items-center gap-2">
                                            <ShieldAlert className="w-4 h-4" /> Anomalies Detected
                                        </h4>
                                        <ul className="list-disc list-inside text-xs text-red-200/80">
                                            {result.metadata_anomalies.map((anom, i) => (
                                                <li key={i}>{anom}</li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Heatmaps Visualization */}
                        {result.heatmaps.length > 0 && (
                            <div className="md:col-span-3 p-6 rounded-2xl border border-slate-800 bg-slate-900/50 backdrop-blur-md">
                                <h3 className="text-slate-400 text-sm font-medium uppercase tracking-wider mb-4 flex items-center gap-2">
                                    <Activity className="w-4 h-4" /> Forensic Heatmap Analysis
                                </h3>
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {result.heatmaps.map((mapUrl, i) => (
                                        <div key={i} className="relative aspect-video rounded-lg overflow-hidden border border-slate-700 group">
                                            <img
                                                src={`http://127.0.0.1:8001${mapUrl}`}
                                                alt={`Heatmap ${i + 1}`}
                                                className="w-full h-full object-cover opacity-80 group-hover:opacity-100 transition-opacity"
                                            />
                                            <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent flex items-end p-4">
                                                <span className="text-white text-xs font-bold uppercase">Analysis Layer {i + 1}</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                        {/* Actions */}
                        <div className="flex justify-center gap-4">
                            <button
                                onClick={() => window.open(`http://127.0.0.1:8001${result.legal_report_url}`, '_blank')}
                                className="flex items-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-500 rounded-xl font-bold transition-all shadow-lg shadow-blue-900/20"
                            >
                                <FileText className="w-5 h-5" /> Download Forensic Report
                            </button>
                            <button
                                onClick={() => setFile(null)}
                                className="px-6 py-3 bg-slate-800 hover:bg-slate-700 rounded-xl font-medium transition-all"
                            >
                                Analyze Another File
                            </button>
                        </div>
                    </motion.div>
                )}
            </main>
        </div>
    );
}
