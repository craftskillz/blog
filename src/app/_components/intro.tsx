"use client";

import RainbowLink from "./rainbow-link";

export function Intro() {
  return (
    <section className="flex-col md:flex-row flex items-center md:justify-between mt-16 mb-16 md:mb-12">
      <h1 className="text-5xl md:text-8xl font-bold tracking-tighter leading-tight md:pr-8">
        Craftskillz
      </h1>
      <div className="text-center md:text-left mt-5 md:pl-8">
        <h4 className="text-lg">
          Un blog de{" "}
          <RainbowLink
            text="crafter"
            link="https://manifesto.softwarecraftsmanship.org/"
            target="_blank"
          />{" "}
          qui s'intéresse à{" "}
          <RainbowLink
            text="l'IA"
            link="https://ai-manifesto.software-craftsmanship.dev"
            target="_blank"
          />
          .
        </h4>
        <p className="text-base italic opacity-70 mt-2">
          Tenter de simplifier ce qui paraît compliqué.
        </p>
      </div>
    </section>
  );
}
