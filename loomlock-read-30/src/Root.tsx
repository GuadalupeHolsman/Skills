import React from "react";
import { Composition } from "remotion";
import { Page12 } from "./Page12";
import TB from "./timing/bookmark.json";
import { Reflex } from "./Reflex";
import TR from "./timing/reflex.json";
import { Chapter } from "./Chapter";
import TC from "./timing/chapter.json";
import { Fits } from "./Fits";
import TF from "./timing/fits.json";
import { Page12v3 } from "./Page12v3";
import T3P from "./timing/v3/page12.json";
import { Reflexv3 } from "./Reflexv3";
import T3R from "./timing/v3/reflex.json";
import { Fitsv3 } from "./Fitsv3";
import T3F from "./timing/v3/fits.json";

export const Root: React.FC = () => (
  <>
    <Composition id="Page12" component={Page12} durationInFrames={TB.total} fps={30} width={1080} height={1920} />
    <Composition id="Reflex" component={Reflex} durationInFrames={TR.total} fps={30} width={1080} height={1920} />
    <Composition id="Chapter" component={Chapter} durationInFrames={TC.total} fps={30} width={1080} height={1920} />
    <Composition id="Fits" component={Fits} durationInFrames={TF.total} fps={30} width={1080} height={1920} />
    <Composition id="Page12v3" component={Page12v3} durationInFrames={T3P.total} fps={30} width={1080} height={1920} />
    <Composition id="Reflexv3" component={Reflexv3} durationInFrames={T3R.total} fps={30} width={1080} height={1920} />
    <Composition id="Fitsv3" component={Fitsv3} durationInFrames={T3F.total} fps={30} width={1080} height={1920} />
  </>
);
