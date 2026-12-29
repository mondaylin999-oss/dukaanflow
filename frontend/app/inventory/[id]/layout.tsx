export function generateStaticParams() {
  return [{ id: "demo" }];
}

export default function InventoryDetailLayout({ children }: { children: React.ReactNode }) {
  return children;
}
