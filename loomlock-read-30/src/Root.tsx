import React from "react";
import { Composition } from "remotion";
import { Bookmark } from "./Bookmark";
import TB from "./timing/bookmark.json";
import { Reflex } from "./Reflex";
import TR from "./timing/reflex.json";
import { Chapter } from "./Chapter";
import TC from "./timing/chapter.json";
import { Fits } from "./Fits";
import TF from "./timing/fits.json";

export const Root: React.FC = () => (
  <>
    <Composition id="Bookmark" component={Bookmark} durationInFrames={TB.total} fps={30} width={1080} height={1920} />
    <Composition id="Reflex" component={Reflex} durationInFrames={TR.total} fps={30} width={1080} height={1920} />
    <Composition id="Chapter" component={Chapter} durationInFrames={TC.total} fps={30} width={1080} height={1920} />
    <Composition id="Fits" component={Fits} durationInFrames={TF.total} fps={30} width={1080} height={1920} />
  </>
);
