import { useNavigate } from "react-router-dom";
import type { GorevOzeti } from "@/api/tipler";
import { DurumRozeti, OncelikRozeti, RiskRozeti, TerminRozeti } from "@/components/Rozetler";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

/** Pano satiri: hangi gorev kimde, hangi durumda, kac gun gecti (kriter 4.3). */
export function GorevTablosu({ gorevler, riskGoster }: { gorevler: GorevOzeti[]; riskGoster: boolean }) {
  const gezin = useNavigate();
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Görev</TableHead>
          <TableHead>İl</TableHead>
          <TableHead>Sorumlu</TableHead>
          <TableHead>Durum</TableHead>
          <TableHead>Öncelik</TableHead>
          <TableHead>Termin</TableHead>
          {riskGoster && <TableHead>Risk</TableHead>}
        </TableRow>
      </TableHeader>
      <TableBody>
        {gorevler.map((g) => (
          <TableRow key={g.id} className="cursor-pointer" onClick={() => gezin(`/gorev/${g.id}`)}>
            <TableCell className="max-w-md font-medium">{g.baslik}</TableCell>
            <TableCell className="text-muted-foreground">{g.il}</TableCell>
            <TableCell className="text-muted-foreground">{g.sorumlu_ad}</TableCell>
            <TableCell><DurumRozeti durum={g.durum} /></TableCell>
            <TableCell><OncelikRozeti oncelik={g.oncelik} /></TableCell>
            <TableCell><TerminRozeti gorev={g} /></TableCell>
            {riskGoster && <TableCell><RiskRozeti skor={g.risk_skoru} riskli={g.riskli} /></TableCell>}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
