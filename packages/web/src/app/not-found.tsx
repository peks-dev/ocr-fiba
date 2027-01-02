import Link from "next/link";

import { AuthFrame, AuthHeading } from "@/components/auth-frame";
import { buttonVariants } from "@/components/ui/button";

export default function NotFound() {
  return (
    <AuthFrame>
      <AuthHeading title="Page not found" description="The link may be old, or the address may have a typo." />
      <Link href="/" className={buttonVariants({ size: "lg" })}>
        Go to your home page
      </Link>
    </AuthFrame>
  );
}
