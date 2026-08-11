import "./globals.css";
import BackgroundCanvas from "@/components/layout/BackgroundCanvas";
import CustomCursor from "@/components/ui/CustomCursor";

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <canvas id="bgCanvas"></canvas>
        <BackgroundCanvas />
        <CustomCursor/>

        {children}
      </body>
    </html>
  );
}