"use client";

import { useState, useCallback } from "react";
import { Upload, FileVideo, FileAudio, FileImage, AlertCircle } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils"; // Assuming cn utility

export default function UploadZone({ onFileSelect }: { onFileSelect: (file: File) => void }) {
    const [isDragging, setIsDragging] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleDragOver = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = () => {
        setIsDragging(false);
    };

    const validateFile = (file: File) => {
        const validTypes = ["image/jpeg", "image/png", "video/mp4", "audio/mpeg", "audio/wav"];
        if (!validTypes.some(t => file.type.includes(t.split("/")[0]))) { // Loose check
            // strict check
            if (!validTypes.includes(file.type) && !file.type.startsWith("video/") && !file.type.startsWith("audio/") && !file.type.startsWith("image/")) {
                setError("Unsupported file type.");
                return false;
            }
        }
        setError(null);
        return true;
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(false);
        const file = e.dataTransfer.files[0];
        if (file && validateFile(file)) {
            onFileSelect(file);
        }
    };

    const handleInput = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file && validateFile(file)) {
            onFileSelect(file);
        }
    };

    return (
        <div
            className={cn(
                "relative w-full max-w-2xl mx-auto h-64 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center transition-all duration-300 backdrop-blur-sm",
                isDragging ? "border-blue-500 bg-blue-500/10" : "border-slate-700 bg-slate-900/50 hover:bg-slate-900/70",
                error ? "border-red-500" : ""
            )}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
        >
            <input
                type="file"
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                onChange={handleInput}
                accept="image/*,video/*,audio/*"
            />

            <AnimatePresence>
                <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="text-center space-y-4"
                >
                    <div className="p-4 bg-slate-800 rounded-full inline-block">
                        <Upload className="w-8 h-8 text-blue-400" />
                    </div>
                    <div>
                        <h3 className="text-xl font-semibold text-white">Upload Media for Analysis</h3>
                        <p className="text-slate-400 mt-2">Drag & drop or click to browse</p>
                        <p className="text-xs text-slate-500 mt-2">Supports JPG, PNG, MP4, WAV, MP3</p>
                    </div>
                </motion.div>
            </AnimatePresence>

            {error && (
                <div className="absolute bottom-4 flex items-center gap-2 text-red-400 text-sm">
                    <AlertCircle className="w-4 h-4" />
                    {error}
                </div>
            )}
        </div>
    );
}
