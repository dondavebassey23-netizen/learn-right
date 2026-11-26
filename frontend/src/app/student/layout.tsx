import { Suspense } from "react";
import StudentShell from "./student-shell";

export default function StudentLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-slate-950 text-white flex items-center justify-center">
          <p className="text-slate-400">Loading...</p>
        </div>
      }
    >
      <StudentShell>{children}</StudentShell>
    </Suspense>
  );
}