---
title: OpenScope Predictive Processing Community Project - Data Release
---

:::{warning} Author list not final
The displayed author list and author order are provisional and will be finalized before manuscript submission.

**[Add or update your authorship contribution](https://data.allenneuraldynamics.org/contributions/add?project=p3_data_release).**
:::

:::{authorship-explorer}
:authors: ./authors.yml
:height: 800px
:::

# Abstract

The OpenScope Community Project consist of team-based open science on a large international scale. Every step of the scientific process is performed in a maximally transparent and inclusive fashion. Anyone around the globe can join and contribute to the project at any point in time. Contributions are preserved, kept public, and freely accesible. The initial project centers on predictive processing, a popular theory in systems neuroscience which assumes brain responses to mostly reflect deviations from expectation. As a first step, researchers performed a collaborative literature review, distilled open questions, and designed experimental paradigms to close the most pressing knowledge gaps. These suggestions then guided data collection at the Allen Institute. Here we release and characterize the resulting data. In order to test for deviations from expectation, "oddball" paradigms were chosen, where repeated patterns of sensory stimulation are violated on purpose. The dataset comprises neuronal measures of mostly neocortical activity during four different kinds of oddball stimuli, including a change in visual feature, sequence, temporal structure, or sensori-motor context. The data also comprises several control conditions as well as standardized procedures to characterize visual responses, such as receptive fields and tuning properties. The data covers three distinct spatial scales. (1) SLAP2 single glutamate vesicle imaging yielded synapse-level resolution of single neuron inputs to primary visual cortex. (2) Linear multielectrode arrays (Neuropixels) across six cortical areas as well as some subcortical structures resulted in single cell spiking measurements as well as extracellular voltages (local field potentials and current source density) with laminar resolution. And (3) two-photon calcium imaging (mesoscope) of primary visual cortex and a neighboring visual area provided access to inter-areal population responses and connectivity. Optogenetic phototagging further enhanced the data by providing insight into specific neuronal (inhibitory) cell types. We elaborate the specifics of the methodology, summarize key statistics, and provide several key analyses to assess data quality. Initial findings on oddball responses are also provided.

(fig-interactive-experimental-design)=
# Background & Rationale

:::{iframe} ./interactive/experimental-design.html
:label: fig-graphical-abstract
:title: Predictive-processing framework, cohorts, and shared stimulus architecture
:placeholder: ./images/figures/generated/figure-01-overview.svg
:width: 100%

Distributed predictive-processing hypotheses motivate multimodal, multi-context recordings. **A,** A visual sequence establishes an expectation (blue), whereas an unexpected oddball produces a prediction-error signal (red). Predictions and errors may be expressed through reciprocal brain-wide pathways, within local cortical populations, and across the dendritic and somatic compartments of individual neurons. **B,** To sample these nested scales within one standardized project, animals progressed from surgery through intrinsic-signal-imaging mapping and habituation before recording with mesoscope two-photon imaging, Neuropixels electrophysiology, or SLAP2 dendritic imaging. **C,** Five cohort timelines show eight outlined habituation and training sessions followed by filled neural recording sessions. Neuropixels and mesoscope sampled both motor- and sequence-habituated cohorts. Neuropixels sampled every context once, whereas mesoscope repeated each context twice; SLAP2 sampled the motor-habituated cohort only.
**D,** Within-session architecture for cross-context comparison: a standard control precedes each context
block and is repeated immediately afterward, followed by shared randomized,
duration, open-loop, receptive-field, and zebra-movie blocks. **E,** The
four contexts and the control and system-identification stimuli used to measure
context-induced changes in response properties. Sources: pinned
[example tables](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/tree/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/examples),
[generator](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/generate_experiment_csv.py),
[Bonsai workflow](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/generic_oddball.bonsai),
and public NWB intervals for
[electrophysiology](https://dandiarchive.org/dandiset/001637/draft/files) and
[mesoscope](https://dandiarchive.org/dandiset/001768/draft/files).
:::

## The challenge of predictive processing research

Predictive processing theories propose that the brain continuously generates predictions about incoming sensory signals and updates its internal models when those predictions are violated. These prediction errors are thought to drive perception, learning, and behavior. While this framework has gained considerable theoretical support, significant conflicts persist in the experimental literature regarding the neural mechanisms that implement predictive computations.

Recently, a group of more than 60 experts in the field collectively reviewed the research corpus of predictive processing litterature [@aizenbud2026neural]. A main finding of this collective effort was that the concept of predictive processing has given rise to multiple, loosely overlapping research fields that differ both in research methodology as well as experimental paradigms. That is, experimental studies on predictive processing range in scope from measurements of single neurons to full brain studies, giving rise to computational models that range from single synapses to large neuronal networks. At the same time, experimental studies on predictive processing use a large variety of different stimuli, giving rise to a variety of computational models that support some but not other paradigms. Existing studies of prediction errors typically employ only one class of mismatch stimulus (e.g., an orientation oddball or a visuomotor mismatch) in isolation, making it impossible to determine whether the observed neural responses reflect a general prediction error mechanism or a stimulus-specific computation. As a consequence, research on predictive processing has grown fragmented both methodologically and conceptually. This fragmentation produced a multitude of gaps in the research landscape that collectively impede coherent assessment of predictive processing as a whole.

## Experimental design

The dataset described in this manuscript was seeded through this community review [@aizenbud2026neural] and was designed to fill these gaps by creating a bridge across both  methods and stimuli. Our dataset combines Neuropixels recordings (providing single-unit resolution across many brain regions simultaneously), mesoscope two-photon imaging (providing cell-type-specific calcium signals across two visual areas in the mouse visual cortex), and SLAP2 imaging (providing subcellular dendritic recording in in the center of VISp). This multi-modal approach allows researchers to address questions about predictive processing at scales ranging from subcellular compartments to brain-wide networks. Each of these methodological modalities were performed *in vivo* using the same standardized experimental paradigm and stimuli (**[Figure 1](#fig-graphical-abstract)**). Our experimental design presents four distinct types of prediction violations (standard oddball, sensorimotor mismatch, temporal sequence mismatch, and duration mismatch) enabling direct comparison of mismatched responses across animals (**[Figure 1](#fig-interactive-experimental-design)**). Together, those multi-modal datasets allow testing of two overarching alternative hypotheses: **(H0)** that different types of prediction errors involve fundamentally distinct neural mechanisms with specialized circuits for each type, or **(H1)** that a common computational principle underlies all mismatch responses, with apparent differences reflecting implementation variations.

### Two cohorts design

To investigate whether prior experience with a specific predictive context influences neural responses to prediction violations, animals were divided into two cohorts that differed in their habituation experience and the order in which experimental sessions were presented. Both cohorts underwent all four mismatch session types, but the session experienced first (and for which animals had extensive prior habituation) differed between cohorts. This design enables within-animal comparison of mismatch responses across contexts, while the between-cohort comparison reveals how learned expectations from habituation shape these responses.

- The **motor cohort** was habituated in a closed-loop visuomotor environment in which locomotion on a running disc controlled the phase of a vertical drifting visual grating stimulus that mimicked optic flow. During habituation (days 6–10, with session durations increasing from 8 to 48 min) and full-length training sessions (\>1 h), animals experienced continuous closed-loop optic flow without any mismatch events.

- The **sequence cohort** was habituated to passively view repeating sequences of drifting gratings (A–B–C–D–grey) without any mismatch events. During habituation (days 6–10, durations 8–48 min) and full-length training sessions (\>1 h), animals viewed these sequences while freely running on the disc, which had no effect on the visual stimulus.

Each cohort were underwent neuronal recording in a specific session order. In both cohorts, the session that matched the habituation context was presented first, ensuring maximal learned expectation for the primary mismatch type. The motor cohort was recorded in the order: sensorimotor mismatch, standard oddball, sequence mismatch, and duration mismatch. The sequence cohort was recorded in the order: sequence mismatch, duration mismatch, standard oddball, and sensorimotor mismatch. Each platform was used in a way that leverage their respective strengths: Experiments using the Mesoscope modality aimed to target the same exact population of neurons across all sessions types twice for a total of 8 cell-matched sessions; experiments using the Neuropixels modality were new probe insertions each day and aimed to record from the same areas (but not the same units) across all 4 types exactly once; experiments on the SLAP2 modality aimed to record the same neuron across all 4 sessions types exactly once. Given a limited throughput, experiments with the SLAP2 platform focused on the motor cohort. Across all modalities, those goals were met with pass/failure rates that are shared below. This cross-modality allocation is summarized in [Figure 1C](#fig-graphical-abstract).

**Four predictive contexts**

The four contexts tested violations of expected visual features (standard oddball), locomotion-linked visual feedback (sensorimotor mismatch), stimulus order (sequence mismatch), and stimulus timing (duration mismatch). Each context was embedded in a common session structure with matched control blocks and shared natural-movie and receptive-field stimuli. Trial tables were pseudo-randomized, while block order was held constant.

The shared within-session architecture and context-specific stimulus selection are summarized in [Figure 1](#fig-interactive-experimental-design). Full session protocols and control-block parameters are described under [Stimuli parameters](#stimuli-parameters) in Methods.

The mismatch repeat count and session length were informed by the five published visual oddball paradigms compared in [Supplementary Table 1](#table-supplementary-oddball-studies). Those studies reported 10--144 required oddball repeats and total session durations ranging from 6 min to 2 h. We therefore set each 26-min context block to 1.35 mismatch events per minute for each of four deviant types (5.4/min combined), targeting approximately 35 repeats per deviant type and 140 mismatch events per context block. This placed per-deviant sampling within the published range while keeping the complete shared block sequence to approximately 71 min, applying the same event rate across all four predictive contexts.

## Multimodal recording hardware

The three recording platforms sampled complementary spatial scales during the shared visual-stimulation paradigm ([Figure 3](#fig-aligned-neural-signals)). Six acute Neuropixels probes targeted distributed cortical and subcortical structures, while mesoscope two-photon calcium imaging sampled eight chronic imaging planes across VISp and VISlm. SLAP2 imaging targeted proximal and apical dendritic compartments of layer II/III pyramidal neurons in VISp. Recordings were collected in separate animals with modality-specific implants; the shared stimulus protocol, rather than simultaneous acquisition, provides the basis for comparisons across platforms. Rig geometry and mouse platforms are shown in [Supplementary Figure 2](#fig-multimodal-pipelines).

## Cell-type identification approaches

The dataset includes complementary approaches to characterize cell types. In the Neuropixels recordings, optogenetic tagging identifies putative somatostatin-expressing interneurons. In a subset of mesoscope mice, post hoc multiplexed fluorescence in situ hybridization (FISH) was used to characterize the molecular identities of functionally imaged neurons. This provides a way to relate responses to cell types identified using a targeted gene panel [@campos2026mfish].

# Methods

::::{dropdown} Show complete Methods
:class: manuscript-methods-dropdown

## Experimental animals

All animal procedures were approved by the Institutional Animal Care and Use Committee (IACUC) at the Allen Institute under protocol 2427 and conducted in accordance with NIH guidelines. Following surgery (see below), all mice were single-housed and maintained on a reverse 12-hour light cycle in a shared facility with room temperatures between 68º and 72ºF and humidity between 30 and 70%. All experiments were performed during the dark cycle. All mice in these experiments were given ad libitum access to food (regular or doxycycline diets) and water.

To systematically collect physiological data, we used standardized data collection and processing pipelines that were previously introduced [@devries2020survey; @groblewski2020headfixation; @durand2023acute; @bennett2024shield; @siegle2021survey]. The data collection workflow progressed from surgical headpost implantation and craniotomy to retinotopic mapping of cortical areas using intrinsic signal imaging, in vivo recording of neuronal activity using various modalities (Neuropixels, Mesoscope two photon imaging, SLAP2 dendritic two-photon imaging), brain fixation and brain histology (see [Figure 1](#fig-graphical-abstract)). We describe each one of those steps in the dedicated sections below. As part of this workflow, all mice were trained on one of two possible cohorts: A motor cohort and a sequence cohort. Details of each cohort is described in the behavioral training section below. Both behavioral cohorts were recorded with the Neuropixels and Mesoscope recording modality. Only the motor cohort was used for SLAP2 experiments. Each modality (Neuropixels, Mesoscope, SLAP2) was recorded with separate mice as they had different, modality-specific brain implants.

### Mesoscopic two-photon calcium imaging experimental animals

For experiments involving calcium imaging of GCaMP8s positive cells, male and female transgenic mice (n=14) with pan-neuronal cortical expression of GCaMP8s were used. Snap25-IRES-Cre [@harris2014anatomical] was bred in-house and crossed with a GCaMP8s reporter line (Oi4), both of which are maintained on a C57BL/6J background. Snap25-IRES-Cre;Oi4 breeding sets consisted of heterozygous Snap25-IRES-Cre mice (JAX stock \#023525) crossed with heterozygous or homozygous TIGRE2-RiboL1-jGCaMP8s-IRES-tTA2 (aka Oi4) mice (JAX stock #039267) [@daigle2018suite; @zhang2023gcamp]. Experimental animals were heterozygous for both transgenes (full genotype Snap25-IRES2-Cre/wt;Oi4(TIT2L-jGCaMP8s-RiboL1-WPRE-ICL-IRES-tTA2-WPRE)/wt). Experimental mice show pan-neuronal expression patterns of GCaMP8s in Snap25-expressing cell populations. All mice (including breeders) were maintained on a 200 mg/kg rodent doxycycline diet (Bio-Serv; Flemington, NJ) to suppress tTA2 activity (and subsequent TRE2 promoter-driven expression) during development. Breeding cages were continuously maintained on a doxycycline diet. At weaning (~p20) mice with correct genotype were transferred to cages with standard chow for the remainder of the experiment (PicoLab 5L0D; Lab Diet, Richmod, IN). Despite limiting GCaMP8s expression during development with doxycycline the mice exhibited a sex-dependent reduction in survival rates at older age; at p200 males had a 72% survival rate while females had a 61% rate, n=123). We were unable to identify a clear, single cause for this reduced survival rate.

### Neuropixels electrophysiology experimental animals

For experiments involving opto-tagging of inhibitory cells, male and female transgenic mice (n=17) expressing ChR2 in Cre-defined cell populations were used. Sst-IRES-Cre mice were bred in-house and crossed with an Ai32 channel rhodopsin reporter line, both maintained on a C57BL/6J background. Sst-IRES-Cre;Ai32 breeding sets consisted of heterozygous Sst-IRES-Cre mice (JAX stock \#028864) crossed with homozygous Ai32(RCL-ChR2(H134R)\_EYFP) mice (JAX stock #024109) [@madisen2012toolbox; @taniguchi2011resource]. Experimental mice were heterozygous for both transgenes (full genotype Sst-IRES-Cre/wt;Ai32(RCL-ChR2(H134R)\_EYFP)/wt). Cre+ cells from Ai32 lines are highly photosensitive, due to expression of Channelrhodopsin-2 [@zhang2006channelrhodopsin].

### SLAP2 experimental animals

For experiments involving simultaneous glutamate and calcium imaging, male and female wild-type C57BL/6J mice from JAX laboratory injected with Cre-dependent hSyn.FLEX.iGluSnFR4f.NGR and CAG.FLEX.RCaMP3 (or jRGECO1a) AAVs (serotype PHP.eB) were used. Sparse labeling was achieved via low titers (6E+8 vg/mL) of CaMKII-Cre virus. For experiments involving dendritic voltage imaging, male and female wild-type C57BL/6J mice from JAX laboratory injected with Cre dependent ASAP7 virus were used.

### Surgery & cranial window procedure: two-photon calcium imaging experiments

A subset of mice received a headpost and cranial window surgery as previously described [@groblewski2020headfixation; @devries2020survey]. Headpost and cranial window surgery was performed on healthy male and female transgenic mice (p54-p80) weighing no less than 14 grams at time of surgery. Pre-operative injections of dexamethasone (3-4.2 mg/kg, S.C.) and ceftriaxone (100-125 mg/kg, S.C.) were administered at 1h before surgery. Additionally, carprofen was administered for pain management (5-10 mg/kg, S.C.), and atropine was administered to suppress bronchial secretions and regulate heart rhythms (0.02-0.05 mg/kg, S.C.). Mice were initially anesthetized with 2-4% isoflurane and placed in a stereotaxic frame (Model# 1900, KOPF; Tujunga, CA), and isoflurane levels were maintained at 1.0-2.0% for surgery. An incision was made to remove skin, and the exposed skull was levelled with respect to pitch (bregma-lambda level), roll and yaw. The stereotax was zeroed at lambda using a custom headframe holder equipped with a stylus affixed to a clamp-plate. The stylus was then replaced with the headframe to center the headframe well at 2.8 mm lateral and 1.3 mm anterior to lambda. The headframe was affixed to the skull with white dental cement (C&B Metabond; Parkell; Edgewood, NY) and once dried, the mouse was placed in a custom clamp to position the skull at a rotated angle of 23° such that the visual cortex was horizontal to facilitate creation of the craniotomy. A circular piece of skull 5 mm in diameter was removed, and a durotomy was performed. A glass coverslip (cut from a single piece of glass to obtain a “stacked” appearance that consisted of a 5 mm diameter “core” and 7 mm diameter “flange”), was cemented in place with Vetbond (3M; St. Paul, MN). Dental cement was then applied around the cranial window inside the well to secure the glass window, and subsequently covered with black tempura paint to reduce glare during imaging. The mouse was given 1.0-1.5mL Lactated Ringers Solution (LRS) to help recover from the surgery and replace lost fluids. Post-surgical brain health was documented using a custom photo-documentation system and animals were assessed one, two, and seven days following surgery for overall health (bright, alert and responsive), cranial window clarity and brain health.

### Surgery & cranial window procedure: Neuropixels experiments

A subset of the mice received the SHIELD surgical procedure, which has previously been described [@bennett2024shield]. The SHIELD procedure was performed on healthy male and female transgenic mice (p53-p139) weighing no less than 14 grams at time of surgery. Pre-operative injections of dexamethasone (3-4.2 mg/kg, S.C.) and ceftriaxone (100-125 mg/kg, S.C.) were administered 1 h before surgery to reduce swelling and postoperative pain. Additionally, carprofen (5-10 mg/kg, S.C.) was administered for pain management, and atropine (0.02-0.05 mg/kg, S.C.) was administered to suppress bronchial secretions and regulate heart rhythms. Mice were initially anesthetized with 2-4% isoflurane and placed in a stereotaxic frame (Model# 1900, KOPF; Tujunga, CA). Isoflurane levels were maintained at 1.0-2.0%, and body temperature was maintained at 37.5°C for the duration of the surgery. An incision was made on the dorsal surface of the skull, and skin was removed in a teardrop shape, exposing the rostral rhinal vein between the eyes, the dorsal surface of the parietal and occipital skull plates, and stopping where the neck muscle begins to attach to the back of the skull. Next, the periosteum was removed from the skull surface to improve adhesion of the cement to the skull and prevent future scabbing and infection. Starting posterior of the left eye, angled forceps were used to separate cheek muscle from the skull, as well as connective tissue and muscle above the left ear. The cheek muscle was then pulled away from the skull and is stretched out so that it makes a seal with the left lateral portion of the well. The exposed skin (and any exposed soft tissue such as the cheek muscle) was then sealed with Vetbond, and the exposed skull was leveled with respect to pitch, roll, and yaw. Once the skull was leveled, bregma was identified using the custom bregma stylus. Without moving the stereotaxic arm in X or Y, the stylus was replaced with a custom “tracer” that provides a guide for marking the craniotomy with respect to bregma. A \#11 scalpel blade (or forceps) was used to etch a faint line in the skull around the tracer, which was then replaced with a shallow trench by lightly drilling without breaking through the skull (NeoBurr EF4). After etching was complete, the tracer was replaced with the headframe, which was then lowered in Z to make contact with the skull. Next, dental cement (C&B Metabond, Parkell) was used to attach the headframe to the skull. Once the cement hardened, the headframe was clamped into a custom frame, and the craniotomy and durotomy were performed. After sterilization, a custom implant was then lowered into the craniotomy. To provide a surface that can be glued to the skull, a flange on the implant extends beyond the cranial window and sits directly on the bone, where it was sealed with Vetbond and attached to the skull Once dry, the vetbond was covered with metabond to further secure the implant to the skull. The inner part of the implant sits on the brain surface. Any areas of exposed skull were then covered with cement. Any white cement on the inside of the well was coated with a layer of black tempura paint to reduce glare during ISI imaging. The mouse was given 1.0-1.5mL Lactated Ringers Solution (LRS) to help recover from the surgery and replace lost fluids. After removing the mouse from anesthesia, but prior to it waking up, a photo-documentation image was acquired. Finally, a removable plastic cap was placed over the well to protect the coated implant from cage debris, and the mouse was returned to its home cage for recovery. Over the following 7-14 days, mice were monitored regularly for overall health, cranial window clarity, and brain health.

### Surgery & cranial window procedure: SLAP2 experiments

A subset of mice received the SLAP2 Visual Cortex laser level procedure. The SLAP2 Visual Cortex laser level procedure was performed on healthy male and female transgenic mice (p53-p139) weighing no less than 14 grams at time of surgery. This is a variation on the Visual Cortex surgery used for the mesoscope experiments. To achieve single cell resolution the optimal angle for the SLAP2 microscope is as close to perpendicular to the craniotomy coverslip as possible. To facilitate this the headframe was attached after the coverslip was secured. This allowed the headframe to be installed on a consistent plane relative to the coverslip, ensuring proper interfacing between the craniotomy and SLAP2 microscope objective. Pre-operative injections of dexamethasone (3-4.2 mg/kg, S.C.) and ceftriaxone (100-125 mg/kg, S.C.) were administered 1 hour before surgery to reduce swelling and postoperative pain and protect against infection. Additionally, carprofen (5-10 mg/kg, S.C.) was administered for pain management, and atropine (0.02-0.05 mg/kg, S.C.) was administered to suppress bronchial secretions and regulate heart rhythms. Mice were initially anesthetized with 4% isoflurane and placed in a stereotaxic frame (Model# 1900, KOPF; Tujunga, CA). Isoflurane levels were maintained at 1.0-2.0%, and body temperature was maintained at 37.5°C for the duration of the surgery. An incision was made on the dorsal surface of the skull. Skin was removed in a teardrop shape; exposing the rostral rhinal vein between the eyes, the dorsal surface of the parietal and occipital skull plates and stopping where the neck muscle begins to attach to the back of the skull. Next, the periosteum was removed from the skull surface to improve adhesion of the cement to the skull and prevent future scabbing and infection. Starting posterior to the left eye, angled forceps were used to separate cheek muscle from the skull, as well as connective tissue and muscle above the left ear. The cheek muscle was then pulled away from the skull and stretched out so that it makes a seal with the left lateral portion of the well. The exposed skin, and any exposed soft tissue such as the cheek muscle, was sealed with Vetbond (3M; St. Paul, MN). The 5mm craniotomy “tracer” provided a guide for marking the craniotomy and was centered at 2.8 mm lateral and 1.3 mm anterior to lambda. Forceps were used to etch a faint line in the skull around the tracer. Using the drill (NeoBurr EF4), without breaking through the skull, the etch was then replaced by a shallow trench. The mouse was rotated clockwise approximately 23 degrees to create a level surface to drill on and help angle the coverslip to accurately interface perpendicularly with the SLAP2 microscope. A well was created with a silicone polymer (Body Double Fast; Smooth-On; East Texas, PA) large enough to encompass the craniotomy and bregma. Craniotomy and durotomy were then performed. The mouse was rotated back 23 degrees counterclockwise for virus injection. A Nanoject III (Drummond; Broomall, PA) was then zeroed at bregma, and virus was injected with a beveled pipette at 3.1 mm lateral, 3.1 mm posterior to and at 3.1 mm lateral, 3.9 mm posterior to bregma, at depths of 0.3 mm and 0.6 mm below surface of the cortex for each point. The mouse was rotated back clockwise approximately 23 degrees to return the craniotomy to an approximately leveled plane relative to pitch, roll, and yaw. A glass coverslip (cut from a single piece of glass to obtain a “stacked” appearance that consisted of a 5 mm diameter “core” and 7 mm diameter “flange”), was lowered into the craniotomy. The 2mm flange was cemented in place with Vetbond. A custom in-house laser leveling tool was used to level the coverslip so that it was perpendicular to the stereotaxic arm. The mouse skull was turned back 23 degrees counterclockwise, and pitch was raised 6 degrees to keep the coverslip in a parallel plane relative to the headframe. This allowed for proper interfacing of the glass coverslip and the SLAP2 microscope when the mouse was head fixed in the headframe. Using the stereotaxic arm, a headframe was lowered onto the skull and secured in place with clear dental cement (C&B Metabond; Parkell; Edgewood, NY), covering all remaining exposed skull. Black tempura paint was applied on top of the clear cement outside the headframe to reduce light leaks. The mouse was given 1.0-1.5mL Lactated Ringers Solution (LRS) to help recover from the surgery and replace lost fluids. After removing the mouse from anesthesia, prior to it waking up, post-surgical brain health was documented using a custom photo-documentation system. Animals were assessed on days one, two, and seven following surgeries for overall health (bright, alert and responsive), cranial window clarity and brain health.

## Intrinsic signal imaging / retinotopic mapping

Intrinsic signal imaging (ISI) measures the hemodynamic response of the cortex to visual stimulation across the full field of view. This retinotopic mapping represents the spatial relationship between the visual field and cortical locations within each visual area. For both Neuropixels and Mesoscope two-photon imaging experiments, retinotopic maps were used to delineate functionally defined visual area boundaries and to guide targeting of in vivo two-photon calcium imaging to retinotopically defined locations in primary and secondary visual areas.

### Animal preparation

For every ISI imaging session, mice were lightly anesthetized with 1–1.4% isoflurane delivered via a SomnoSuite system (model 715; Kent Scientific, CT, USA) at a flow rate of 100 mL/min, supplemented with ~95% O₂ (Pureline OC4000; Scivena Scientific, OR, USA). Lubricating eye ointment (Lacri-Lube; Refresh) was applied to maintain corneal hydration and clarity during anesthesia. Mice were positioned on a lab jack and head-fixed such that the cranial window was normal to the imaging axis. The head frame and clamping mechanism ensured consistent positioning of the eye relative to the stimulus monitor across experiments.

### Image acquisition system

To map retinotopic organization and standardize data acquisition, a custom ISI system coupled to visual stimulation was used. The cortical surface was illuminated with a ring of independently controlled LEDs, including green (peak λ = 527 nm, FWHM = 50 nm; Cree Inc., C503B-GCN-CY0C0791) and red (peak λ = 635 nm, FWHM = 20 nm; Avago Technologies, HLMP-EG08-Y2000) wavelengths mounted on the objective. A tandem lens configuration (Nikon Nikkor 105 mm f/2.8 rear lens and Nikon Nikkor 35 mm f/1.4 front lens) provided 3.0× magnification (M = 105/35). The back focal plane of the front lens was positioned adjacent and coplanar to the cranial window (working distance: 46.5 mm). A bandpass filter (Semrock FF01-630/92 nm) was used to preferentially transmit longer-wavelength reflectance signals while minimizing contamination from the stimulus monitor and ambient light.

Image acquisition and illumination were controlled via custom Python software. Images were acquired using an Andor Zyla 5.5 10-tap sCMOS camera at 40 Hz, with frame timing governed by the camera’s 40 MHz hardware clock. Image acquisition and stimulus presentation were synchronized via hardware triggering from a National Instruments digital I/O board. Raw images (2560 × 2160 pixels, 16-bit) were spatially (4×4) and temporally (4×) binned to yield 640 × 640 pixel frames at 10 Hz with 32-bit dynamic range and an effective pixel size of 10 µm.

### Intrinsic imaging visual stimulus

The lambda–bregma axis of the skull was oriented at a 30° pitch relative to horizontal, corresponding to an eye position approximately 60° lateral to the midline and 20° above the horizon [@oommen2008eye]. A 24″ monitor was positioned 10 cm from the right eye to maximize visual field coverage. The monitor was rotated 30° relative to the dorsoventral  axis and tilted 70° relative to the horizon to maintain perpendicularity to the optic axis.

The visual stimulus consisted of a drifting bar containing a contrast-reversing checkerboard pattern on a gray background. The bar swept across the four cardinal directions at 0.1 Hz, with 10 repetitions per direction [@kalatsky2003intrinsic]. The bar measured 20° × 155°, with individual checker squares of 25°. Stimuli were spatially warped to approximate a spherical visual field projection on a flat display [@marshel2011specialization].

### Image acquisition and processing

A high-resolution image of the cortical vasculature was first acquired under green illumination to serve as a fiducial reference. The imaging plane was then defocused 500–1500 µm below the surface to capture intrinsic signals. Up to 10 ISI time series were collected per experiment.

Time series were preprocessed by removing the time-averaged pixel intensity (DC component) to improve signal-to-noise ratio. A discrete Fourier transform (DFT) was computed at the stimulus frequency. Phase maps were generated from the phase angle of the DFT and used to map visual field position onto cortical coordinates. Sign maps were derived by computing the sine of the angle between the gradients of the altitude and azimuth phase maps. Final sign maps were averaged across at least three time series (minimum of 30 sweeps per direction).

### Automated sign map segmentation and annotation

For each experiment, visual field sign maps were segmented into distinct visual areas using an automated algorithm (adapted from [@garrett2014topography]). Segmentation was based on three criteria: (1) each area contains a uniform visual field sign, (2) each area represents a unique (non-redundant) portion of visual space, and (3) adjacent areas with the same sign exhibit redundant visual field representations.

### Eccentricity and target map generation

Eccentricity maps were computed relative to the center of visual space (0° azimuth, 0° altitude). When the eye is properly aligned, this point corresponds approximately to the anatomical center of V1. The eccentricity at the V1 centroid was used as a quality control metric to identify experiments with significant eye misalignment (\>15°).

To define target regions for two-photon imaging, eccentricity maps were thresholded to include locations within 10° of the V1 center. These targeting maps were overlaid onto vasculature images to provide fiducial landmarks for aligning imaging fields across sessions and ensuring retinotopic consistency.

### ISI quality control

Quality control of ISI-derived maps consisted of four steps:

1.  Brain surface and vasculature images were inspected before and after acquisition for clarity, focus, and cranial window positioning.

2.  Individual trials were evaluated for sufficient visual coverage, continuity of phase maps, localization of amplitude maps, and expected sign map organization. Only trials meeting these criteria were included (minimum of three trials).

3.  Automated segmentation was required to identify at least six visual areas (VISp, VISlm, VISrl, VISal, VISam, VISpm).

4.  Final maps were assessed for visual field coverage (35–60° altitude, 60–100° azimuth), minimal bias (\<10° range imbalance), alignment of the retinotopic center with the V1 centroid, and minimum V1 area (\>2.8 mm²).

## Behavioral training

Mice were trained in individual sound-attenuating enclosures arranged in clusters. Each enclosure was arranged similarly to that of the mesoscope two-photon microscope, SLAP2 two-photon imaging microscope and the Neuropixels rigs. A 24” LCD monitor was positioned 15 cm from the mouse’s right eye, with the sagittal axis of the head parallel to the screen. A registered headframe clamp was attached to a behavior stage equipped with kinematic mounts to ensure repeatable placement of the stage in the enclosure. Each stage consisted of a fixed-position headframe clamp and adjustable running wheel. Enclosures were equipped with a camera coupled with IR illumination to monitor mouse activity. Those videos were recorded but kept temporarily on disk.

Animals received a 2-week training procedure following a previously published head-fixation habituation protocol [@devries2020survey].

Habituation to handling and head-fixation was performed for five days: On days 1-2 mice were removed from the home cage and gently handled for 1-2 min. On days 3-5 mice were removed from the home cage and handled for 1-2 min, then head-fixed by securing the headframe in the behavior stage clamping mechanism. The stage was then placed in the lit behavior enclosure for 5-10 min.

Passive behavior training was then performed to habituate mice to extended periods of head-fixation and expose the mice to visual stimuli. On days 6-10 mice were removed from the home cage and handled for 1-2 min. Mice were then head-fixed to the behavior stage and the stage was placed in the behavior enclosure. A set of full-screen stimuli was displayed for increasing periods. Visual stimuli were displayed for increasing durations of 8, 18, 28, 38, and 48 min on days 6 through 10, respectively.

The habituation protocol included two cohorts of mice. (1) The **sequence cohort** passively viewed a repeating sequence of four drifting gratings (90°–45°–0°–45°) followed by a grey inter-sequence interval, without any mismatch events. Each element was presented for 250 ms, and gratings were full-field (0.04 cpd, 2 Hz temporal frequency, 100% contrast). Animals were free to walk and rotate the disc beneath their body; however, disc rotation had no effect on the stimuli presented on the screen. This established a learned expectation for the sequential structure. (2) The **motor cohort** was habituated in a closed-loop paradigm in which locomotion on the running disc controlled the phase of a full-field sinusoidal grating (0° orientation, 0.04 cpd) via a rotary encoder. This configuration approximated natural visual flow, such that forward locomotion produced corresponding backward grating motion consistent with that experienced by a freely moving mouse. No mismatch events were presented during any habituation sessions in either cohort. The full-length habituation sessions additionally included control blocks (standard control, sequential control, jitter control, open-loop prerecorded, natural movie, and receptive field mapping) identical to those used in the experimental sessions, further habituating the animals to the full session structure.

## Visual stimulation

All visual stimuli were generated using BonVision [@lopes2021bonvision], an open-source visual environment package running within the Bonsai reactive programming framework [@lopes2015bonsai]. For behavior training, Neuropixels recordings and mesoscope imaging, stimuli were rendered at 60 Hz and displayed on a gamma-calibrated ASUS PA248Q LCD monitor (1920 × 1200 pixels, 55.7 cm wide, 60 Hz refresh rate) positioned 15 cm from the animal's right eye (see [Figure 1](#fig-graphical-abstract)). A spherical warping correction (BonVision SphereMapping) was applied to all stimuli to compensate for the close viewing distance and flat display geometry, ensuring that apparent size, speed, and spatial frequency were constant across the visual field as seen from the mouse's perspective. The monitor subtended 120° × 95° of visual space. Mean luminance was 50 cd/m². Stimulus timing was synchronized to neural recordings via a photodiode placed on a sync square region of the monitor that alternated between black and white every 60 frames, and via digital synchronization pulses sent to a National Instruments digital board. The full stimulus code, Bonsai workflow, and parameter files are available on the project's GitHub repository ([https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing)). For SLAP2 recordings, the stimulation screen was smaller to account for physical constraints of the SLAP2 rig.

For each session, a stimulus table (CSV file) was generated programmatically by a Python script (generate_experiment_csv.py) using a session-specific random seed derived from the session UUID and timestamp, ensuring unique trial sequences across sessions while maintaining reproducibility. This CSV table specified all trial parameters (orientation, spatial frequency, temporal frequency, contrast, duration, delay, position, phase, trial type, and block membership) and was read by the Bonsai workflow (generic_oddball.bonsai) to drive stimulus presentation in sequence.

Pinned generated example tables are available for
[standard oddball](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/examples/visual_mismatch_example.csv),
[sensorimotor mismatch](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/examples/sensorimotor_mismatch_example.csv),
[sequence mismatch](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/examples/sequence_mismatch_example.csv), and
[duration mismatch](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/examples/duration_mismatch_example.csv),
together with the [table generator](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/generate_experiment_csv.py)
 and [Bonsai presentation workflow](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/blob/0365ae32f0f0473320ed202b7c5d2bce6cf5df6b/code/stimulus-control/src/Mindscope/generic_oddball.bonsai).
Exact synchronized tables for recorded sessions are stored as NWB `TimeIntervals`
in the public [electrophysiology](https://dandiarchive.org/dandiset/001637/draft/files)
and [mesoscope](https://dandiarchive.org/dandiset/001768/draft/files) Dandisets.
The example CSVs define the protocol and schema; they are not a replay of a
particular recorded session.

The `Duration` and `Delay` values in these tables, and the durations in
[Stimuli parameters](#stimuli-parameters), are requested (nominal) values; a
row's `Delay` is the grey interval before its stimulus. On the Neuropixels and
mesoscope rigs (measured refresh 59.95 Hz), presentations lasted whole numbers
of frames: most 343 ms gratings were shown for 22 frames (367 ms) and the 250 ms
elements for 16 frames (267 ms). The synchronized `start_time` and `stop_time`
values in their NWB tables give this displayed timing. In the SLAP2 NWB tables,
`stop_time` is `start_time` plus the nominal `Duration`.

In the sensorimotor mismatch context, the phase of the drifting grating was coupled to the angular position of the running disc via a rotary encoder. The wheel-to-visual coupling was computed as: phase (radians) = 2π × R × θ / tan(1/f × π/180), where R is the wheel radius-to-screen ratio (0.36), θ is the wheel angle in degrees, and f is the spatial frequency (0.04 cpd). This coupling was calibrated so that the resulting visual flow approximated the optic flow a freely moving mouse would experience during forward locomotion.

(stimuli-parameters)=
## Stimuli parameters

All drifting grating stimuli shared the following base parameters unless otherwise specified: spatial frequency 0.04 cpd, temporal frequency 2 Hz, 100% contrast, sinusoidal luminance profile, full-field extent (360° diameter with spherical correction). For the standard oddball, sequence mismatch, and duration mismatch sessions, gratings drifted at a fixed temporal frequency of 2 Hz. For the sensorimotor mismatch session, the grating phase was updated at 30 Hz (every other video frame) based on wheel rotation, with temporal frequency set to 0 in the stimulus table (wheel-controlled mode). Oddball/mismatch events occurred at a rate of 1.35 per minute per deviant type (5.4/min total across four deviant types) in all session types. The four session types and shared control blocks are described below.

### Session type 1: Standard oddball

Full-field sinusoidal drifting gratings were presented in a classical oddball paradigm. The standard stimulus (0° orientation, 0.04 cycles per degree, 2 Hz temporal frequency, 100% contrast) was presented with high probability, with each trial consisting of a 343 ms stimulus presentation followed by a 343 ms grey inter-stimulus interval (686 ms total trial duration). Deviant stimuli occurred randomly at a combined rate of 5.4 per minute (1.35/min per type) and included: orientation deviants at 45° and 90°, a halt deviant (temporal frequency set to 0, producing a stationary grating), and an omission deviant (contrast set to 0, producing a blank screen).

### Session type 2: Sensorimotor mismatch

Optic flow was coupled to the animal's locomotion on the running disc, creating a closed-loop visuomotor environment. A full-field sinusoidal grating (0° orientation, 0.04 cpd) was displayed with its phase updated at 30 Hz based on wheel rotation. The coupling gain was set such that the visual flow was consistent with that experienced by a freely moving mouse. Mismatch events were introduced by transiently decoupling visual flow from locomotion for 343 ms. Mismatch types (each at 1.35/min) included: motor halt (temporal frequency set to 0, freezing grating motion despite continued locomotion), motor omission (contrast set to 0, removing the grating entirely), and motor orientation changes (grating orientation shifted to 45° or 90° while drifting at 2 Hz independent of the wheel). A minimum interval of 2 s separated consecutive mismatch events, with a 5 s buffer at the start and end of the block.

### Session type 3: Sequence mismatch

Animals were presented with repeating five-element sequences of drifting gratings. Each sequence consisted of four oriented gratings (90°–45°–0°–45°) followed by a grey inter-sequence interval with each element presented for 250 ms, yielding a total sequence duration of 1.25 s. All gratings were full-field (0.04 cpd, 2 Hz temporal frequency, 100% contrast). Mismatch events were introduced by substituting the third element (normally 0°) of a sequence at a combined rate of 5.4 mismatch sequences per minute. Mismatch types included: orientation substitution to 45° (producing a repeated element where a change was expected), orientation substitution to 90° (introducing a novel orientation), halt (stationary grating), and omission (blank screen at the substitution position).

### Session type 4: Duration/temporal mismatch

Full-field sinusoidal drifting gratings (0° orientation, 0.04 cpd, 2 Hz temporal frequency, 100% contrast) were presented with a standard trial structure of 343 ms stimulus followed by a 343 ms delay (686 ms total). Temporal prediction violations were introduced by altering the inter-stimulus delay while keeping the stimulus duration constant. Deviant delays included 150 ms (shorter than expected), 500 ms, and 1000 ms (longer than expected), each occurring at 1.35/min. Omission deviants (contrast = 0) were also included at 1.35/min.

### Shared session design

All four session types shared an identical set of control blocks presented before and after the main mismatch block, enabling cross-session normalization and quality assessment. Each session comprised the following blocks in order:

1.  Standard control block (6.4 min): 14 grating orientations (spaced every 22.5° from 0° to 315°) plus omission and halt trials, each repeated multiple times and presented in shuffled order. Each trial used the standard 343 ms stimulus + 343 ms delay structure (0.04 cpd, 2 Hz, 100% contrast, full-field). This block provides orientation tuning curves and adaptation-free baselines.

2.  Main mismatch block (26 min): The session-specific mismatch paradigm (standard oddball, sensorimotor, sequence, or duration mismatch, as described above).

3.  Standard control block (6.4 min): A repeat of the first control block, enabling assessment of response stability over the session.

4.  Sequential control block (4.7 min): The same 14 orientations plus omissions and halts as in the standard control block, but presented with 250 ms duration (matching the temporal structure of the sequence mismatch paradigm) and shuffled randomly without sequential structure. This serves as a non-sequential baseline for the sequence mismatch session.

5.  Jitter (duration) control block (6.4 min): Gratings (0° orientation, standard parameters) presented with seven different inter-stimulus delays (150, 343, 500, 750, 1000, 1500, and 914 ms), each repeated uniformly across the block, plus omission trials. This provides a matched-stimulus baseline for the duration mismatch session, where all delays occur with equal probability.

6.  Open-loop prerecorded block (6.4 min): A shared pre-recorded wheel-derived phase trajectories (sampled at 30 Hz from previous running sessions) drove the grating phase in open loop, replicating naturalistic visual flow patterns without actual closed-loop coupling. Motor mismatch events (orientation changes, halts, and omissions, each at 1.35/min) were injected into this playback, providing a sensorimotor mismatch control condition where the animal's locomotion does not match the visual flow.

7.  Natural movie block (10 min): A naturalistic "zebra noise" movie (120° × 95° visual field, 30 fps, 300 s duration, presented twice) was displayed [@skriabine2026zebra]. This stimulus serves as a shared reference for cross-session and cross-modality comparison, and provides a rich stimulus for characterizing neural response properties.

8.  Receptive field mapping block (5 min): A small drifting grating patch (20° diameter, 0.08 cpd, 4 Hz temporal frequency, 80% contrast) was presented at 81 positions on a 9 × 9 grid spanning ±40° of visual space in 10° steps. Three orientations (0°, 45°, 90°) were tested at each position with 5 repeats, using 250 ms presentations. This block enables estimation of spatial receptive fields for individual neurons.

(neuronal-recording-modalities)=
## Neuronal recording modalities

### Neuropixels extracellular electrophysiology

#### Habituation to the Neuropixels rigs.

Prior to the first recording, mice were habituated to the Neuropixels rigs every day for a week. These sessions were similar to the recording session in length but did not include oddballs. There were 2 cohorts of mice, one exposed to motor stimuli and the other to the sequence stimuli (see stimuli description).

#### Implant design for recordings

The implant was designed as stated in the surgery section and was described previously [@bennett2024shield]. Briefly, we created a CAD file with holes strategically placed above the areas of interest for our study (see [Supplementary Figure 1](#fig-supp-neuropixels-implant-trajectories)). Some hole coordinates have been previously validated to allow targeting of areas such as the center of VISp, and other hole coordinates were derived from publications, such as VISa [@lyamzin2019parietal]. Hole positions were adjusted using Pinpoint [@birman2023pinpoint]. Note that the placement of the implant on the brain can vary slightly due to mouse-to-mouse variability and surgical precision. Planned hole coordinates and diameters are transcribed below from the [source implant slide](./figure_sources/google-slides/slide-15-neuropixels-implant.png). AP and ML coordinates are relative to bregma; D1 and D2 retain the source's two diameter labels. Planned trajectories and implant-hole geometry are shown alongside the recorded trajectories in [Supplementary Figure 1](#fig-supp-neuropixels-implant-trajectories).

(neuropixels-implant-coordinates)=
| Probe port | AP (mm) | ML (mm) | D1 (mm) | D2 (mm) |
| --- | ---: | ---: | ---: | ---: |
| A | -0.1 | 0.8 | 0.75 | 0.75 |
| B | -2.0 | 2.0 | 1.0 | 1.0 |
| C | -3.7 | 2.3 | 0.75 | 0.75 |
| D | -3.9 | 4.2 | 1.2 | 0.75 |
| E | 1.5 | 2.6 | 0.75 | 0.75 |
| F | 2.7 | 1.5 | 0.75 | 0.75 |

#### SORTA-Clear plug removal and agarose application

To prepare the brain for recording, the SORTA-Clear coating over the implant is removed and replaced with a temporary layer of Kwik-Cast (World Precision Instruments). The mouse is anesthetized with isoflurane (5% induction, 1-2% maintenance, 100% O2) and eyes protected with ocular lubricant (I-DROP, VetPLUS). Body temperature is maintained at 37.5°C (TC-1000 temperature controller, CWE, Incorporated). The well is cleaned of any debris using ethanol swabs. Then, the inside of the well surrounding the SORTA-Clear plug is painted with white Metabond to improve visibility during probe insertion. Once the Metabond is dry, the well is flooded with enough ACSF to completely submerge the SORTA-Clear sheet, which is then removed with small forceps, starting at the anterior or posterior end of the sheet and peeling gently to remove it in one piece. Once the SORTA-Clear sheet is completely detached from the implant, the edges of implant holes are tested with small forceps to ensure all holes are free of SORTA-clear or debris. ACSF is removed from the well using Sugi spears (Kettenbach) and the well is filled with Kwik-Cast. Once the Kwik-Cast is fully dry, a plastic protective cap is secured on the well to protect against debris and the mice are returned to their home cage. This preparation is generally performed Fridays for recordings on Mondays to avoid using isoflurane on the day of experiment.

#### Head fixation.

On the day of recording, the mouse is removed from its home cage and clamped to the running wheel on the experimental rig. Wheel height is adjusted as needed for each mouse. Once head-fixed, the protective well cap and Kwik-Cast layer are removed. The ground wire is tucked into the side of the well and any excess debris cleaned using a Sugi spear or cotton tipped applicator. Approximately 0.2ml of agarose (4%: 0.4 g of BioRad Low Melt and 0.4 g of Sigma agarose high electroendosmosis in 20.2 ml ACSF [@durand2023acute] is applied in a smooth layer over the entire implant surface and ground wire. After popping any large bubbles, the agarose is allowed to set for ∼10 seconds. To prevent the agarose from drying out during the experiment, a layer of silicon oil is applied over exposed agarose with a toothpick. At the end of the experiment, the agar is removed and replaced with Kwik-Cast.

The 3D-printed protective cone was then lowered to prevent the mouse’s tail from striking the probes. An infrared dichroic mirror was placed in front of the right eye to allow the eye-tracking camera to operate without interference from the visual stimulus.

#### Grounding.

A 32 AWG silver wire (A-M Systems) is epoxied to the headframe during the implant surgery and served as the ground connection. The wire is pre-soldered to a gold pin embedded in the headframe well, which mates with a second gold pin on the protective cone. This second gold pin is connected to both the behavior stage and the probe ground. Prior to the experiment, the brain-to-probe ground path is checked using a multimeter. The reference connection on the Neuropixels probes is permanently soldered to ground using a silver wire, and all recordings are made using the tip reference configuration. The headstage grounds (which are contiguous with the Neuropixels probe grounds) are connected with 36 AWG copper wire (Phoenix Wire). All probes are connected in parallel to animal ground.

#### Neuropixels probes

All neural recordings were carried out with Neuropixels 1.0 probes [@jun2017neuropixels], as previously described [@siegle2021survey; @durand2023acute]. The 384 electrodes closest to the tip are used, providing a maximum of 3.84 mm of tissue coverage. The signals from each recording site are split in hardware into a spike band (30 kHz sampling rate, 500 Hz highpass filter) and a [Local Field Potential](https://www.sciencedirect.com/topics/neuroscience/local-field-potential) (LFP) band (2.5 kHz sampling rate, 1000 Hz lowpass filter). Our goal was to insert six probes into the same mouse’s brain on each of 4 consecutive days. To distinguish the paths of these different penetrations, we use two dyes, CM-DiI (1 mM in ethanol; ThermoFisher Product \#V22888) on day 1 and 2 and CM-DiD (1mM in ethanol; AAT Bioquest catalogue number 22060) on day 3 and 4. The probes are coated with dye before recordings by immersing them at least 3mm into a well filled with dye. Each probe are dipped five times to ensure adequate coating.

#### Neuropixels probe insertion

Our custom experimental rig can insert up to six Neuropixels probes simultaneously (see [Supplementary Figure 2](#fig-multimodal-pipelines)). Each probe is mounted on a separate 3-axis micromanipulator with a 15 mm travel range (New Scale Technologies, Victor, NY). Probes are driven to their target holes and lowered to the surface of the brain while the experimentalist monitores a camera feed to avoid vasculature and watches real-time signals on the OpenEphys GUI to identify activity indicative of the brain surface. If the probe need adjustment when attempting to insert (e.g. to avoid vessels), the probe are completely retracted out of the silicon oil to prevent probe bending. Once all probes reach the brain surface, each probe is zeroed and set to insert 3100 μm deep at 200 μm/min and then retracted 100 μm to their final depths to reduce tissue compression and subsequent electrode zdrift relative to the brain. Once all probes reach their final depth, the probes are allowed to settle for ∼30 minutes, and a photo documentation of the inserted probes is captured. Sometimes a probe can not be inserted into its assigned hole, failures are generally due to dura regrowth. Overall, we achieved a penetration success of 5.8 probes per session.

#### Data acquisition and synchronization.

Neuropixels data is acquired at 30 kHz (spike band) and 2.5 kHz (LFP band) using the Open Ephys GUI [@siegle2017openephys]. Gain settings of 500× and 250× are used for the spike band and LFP band, respectively. Probes are connected to a PXIe card inside a National Instruments chassis.

Videos of the eye, body and face are acquired at 60 Hz. The angular velocity of the running wheel is recorded at the time of each stimulus frame, at approximately 60 Hz. Synchronization signals for each frame are acquired by a dedicated computer with a National Instruments card acquiring digital inputs at 100 kHz, which is considered the master clock. A 32-bit digital ‘barcode’ is sent with an Arduino Uno (SparkFun DEV-11021) every 30 s to synchronize all devices with the neural data. Each Neuropixels probe has an independent sample rate between 29,999.90 Hz and 30,000.31 Hz, making it necessary to align the samples offline to achieve precise synchronization. The synchronization procedure uses the first matching barcode between each probe and the master clock to determine the clock offset, and the last matching barcode to determine the clock scaling factor.

To synchronize the visual stimulus to the master clock, a silicon photodiode (PDA36A, Thorlabs) was placed on the stimulus monitor above a “sync square” that alternated between black and white every 60 frames.

#### Stimulus Monitor

We lower a black curtain over the front of the rig, placing the mouse in complete darkness except for the visual stimulus monitor. Visual stimuli are generated using custom scripts based on PsychoPy<sup>9</sup> and are displayed using an ASUS PA248Q LCD monitor, with 1,920 × 1,200 pixels (55.7 cm wide, 60 Hz refresh rate). Stimuli are presented monocularly, and the monitor is positioned 15 cm from the right eye of the mouse and spans 120° × 95° of visual space before stimulus warping. Each monitor is gamma corrected and has a mean luminance of 50 cd m<sup>−2</sup>. To account for the close viewing angle of the mouse, a spherical warping is applied to all stimuli to ensure that the apparent size, speed and spatial frequency were constant across the monitor as seen from the mouse’s perspective.

#### Probe removal and cleaning

After each experiment, the probes are retracted from the brain at a rate of ~3000*μ*m/min and the mouse is removed from head fixation and returned to its home cage. If another recording session is to occur the same day, the probes are then immersed in a well of freshly made 1% Tergazyme mixed with agarose for 5 minutes to remove excess residue, followed by immersion in 1% Tergazyme for 30 minutes, immersion in Milli-Q water for 25 minutes, and dipped in 100% isopropyl alcohol for 1 minute. After the last recording session of the day, the probes are immersed in a well of freshly made 1% Tergazyme for ~12 hours.

#### Quality Control for Neuropixels recording sessions

Possible QC failure can come from these cases: white foam buildup on the edge of the eye covering the pupil, software failures compromising critical data streams, visual stimulus synchronizing failure, cortical bleeding or compromised brain health resulting in low unit activity and/or atypical visual responses, gap in data acquisition and discovery of purulent material over right hemisphere during ex-vivo imaging. Out of a total of 56 sessions, 12 are excluded for eye foam.

#### Neuropixels unit quality control

The unit-quality analyses in [Figure 6](#fig-ecephys-qc-dashboard) used a committed
pool of 192,273 sorted units from 59 sessions across
16 mice ([DANDI:001637](https://dandiarchive.org/dandiset/001637/draft)). The excluded
60th session, mouse 832691 on 2026-03-25, failed session-inventory QC because of
mouse stress, whereas session `830851_2026-03-17` (also tagged for mouse stress in
the inventory) was retained in the 59-session cohort. Unit anatomy was
assigned via the extremum electrode channel. Population panels B, C, D, F, and G
retained 23,045 units with ISI violations ratio < 0.01 (1.5 ms refractory
threshold), presence ratio > 0.90, amplitude cutoff < 0.10, and peak-channel
waveform SNR ≥ 3.0, together with non-negative depth from cortical entry and
exclusion of unannotated (`void`) channels. Designated initial and final session
groups were compared, where available, using empirical cumulative distributions
of SNR, ISI violations ratio, and peak-to-peak unit-location drift.
Zero-violation ratios are displayed at $10^{-6}$ on logarithmic axes; the drift
display is limited to the 99th percentile without discarding retained values.
These comparisons concern repeated acute insertions, not tracking the same
neurons across days. Recording-day yield in panel D divides each session's
retained units by the recorded probe count and normalizes to each mouse's
day-1 baseline.

Here, the ISI violations ratio is SpikeInterface's contamination estimate (Hill et al. formulation)—normalizing the observed rate of inter-spike intervals shorter than 1.5 ms by the rate expected from independent Poisson spikes at each unit's overall firing rate—rather than reporting the raw percentage of refractory-violating spikes. Presence ratio measures the fraction of 60 s recording bins containing spikes, amplitude cutoff estimates the fraction of spikes missed below the detection threshold from the spike-amplitude distribution, and waveform SNR and peak-to-peak unit-location drift are illustrated directly in panels A and E. For the depth profile in panel G, depth from cortical entry is measured downward from the shallowest CCFv3-annotated (non-`void`) electrode (0 µm), averaged per mouse in 50 µm bins, and plotted with the color scale capped at the 99th percentile across populated bins.

#### Optotagging protocol

At the end of every experiment, an optotagging protocol is run during which the cortical surface is stimulated with blue light. In Sst-IRES-Cre/wt;Ai32(RCL-ChR2(H134R)\_EYFP)/wt mice, this protocol allowes us to identify putative Sst+ cortical interneurons by an increase in spiking activity time-locked to laser stimulation (and consequent ChR2 activation). Blue light is delivered by a 473 nm laser (Laser Quantum, model Ciel or Cobolt model 06-MLD). The light source is coupled to a 400 μm diameter fiber optic cable (Thorlabs) or bifurcated fiber bundle (Thorlabs, BFYL4LF01), with the tip(s) positioned such that blue light illuminates the entire cranial window. Two types of stimuli at 3 different light levels are randomly interleaved: a 10 ms pulse, and a 1s raised cosine ramp. For the pulse stimulus, a 0.5 ms ramp is applied at the beginning and end of the pulse. Stimuli are presented at intervals of 1.5 s plus a uniformly distributed delay between 0 and 0.5 s. Representative laser-aligned responses and session-level yield summaries are shown in [Figure 9](#fig-supp-optotagging-heatmaps).

#### Clearing with life canvas

We use published protocols to perform the tissue sample preparation steps for clearing a whole mouse brain. Briefly, the brain is perfused and fixed in 4% paraformaldehyde in order to prepare it for light sheet microscopy. In a timeline of two weeks, the brain will be stripped of lipids [@myers2023delipidation] and rendered transparent in an index matching solution [@myers2023indexmatching], allowing for viewing the morphology of anatomical brain structures. Then the brain is embedded in agarose for imaging [@myers2023embedding]. This protocol collection is ideal for experiments where high quality clearing is desired for imaging finer cell structures that are located deep in the brain, or when it is necessary to preserve endogenous fluorescence.

#### Imaging of cleared brains for Neuropixels probe trajectory

Agarose blocks containing cleared mouse brains were fixed to the sample arm of a light sheet microscope (LifeCanvas Technologies) and submerged into an immersion oil bath matching the refractive index for the clearing technique described above (Cargille Laboratories). Specimens were oriented such that the light sheet and focal plane aligned to the transverse anatomical plane with the superior surface closest to the imaging objective and the excitation light entering from either the left or right hemisphere, determined relative to the sagittal mid-plane. Data was collected using a 4X 0.20 NA objective, modified to 3.6X for oil immersion, stepped axially to produce voxels 2.0 x 1.8 x 1.8 𝞵m^3 in (z, y, x).

Raw data was then packaged with relevant metadata, uploaded to cloud storage, and used to create derived data, including contiguous image volumes for each channel, transform fields mapping to/from the Allen CCFv3, and neuroglancer viewer links for visualizing results.

### Mesoscope two-photon calcium imaging

Multi-plane calcium imaging was performed using a dual-beam mesoscope (Multiscope), enabling simultaneous imaging of two planes and effectively doubling imaging throughput (Orlova, Tsyboulski, Najafi et al., 2020). The system builds on the 2P-RAM platform (Sofroniew et al., 2016) with a compact optomechanical add-on that introduces a second excitation beam and simplifies alignment.

The dual-beam configuration consists of: (1) a delay line to split the excitation beam and temporally offset one beam by half the laser pulse period; (2) a secondary z-scanner to independently position each beam along the axial (z) dimension; and (3) a custom demultiplexing unit. Temporal encoding of the excitation beams enables separation of fluorescence signals based on photon arrival time at the detector. Laser excitation was provided by a Coherent Axon laser operating at 910 nm.

The system was controlled using customized ScanImage software (Vidrio Technologies) in conjunction with an in-house workflow sequencing engine (WSE; see below). Emitted fluorescence was detected with a single photomultiplier tube (PMT), and signals from the two imaging planes were separated using a custom analog demultiplexing circuit (Orlova et al., 2020). Demultiplexing was achieved by multiplying the PMT signal with two complementary square waveforms corresponding to the temporal windows of each excitation beam.

The integration window (6.25 ns; half the laser pulse period) does not fully capture the fluorescence decay, resulting in partial signal bleed-through between channels (~10% inter-plane crosstalk). This residual crosstalk was reduced using an independent component analysis (ICA)-based demixing algorithm (see below). National Instruments data acquisition hardware (PXI chassis, PXIe-6363 boards) was used for system control and data acquisition.

To coordinate hardware and software components, a workflow sequencing engine (WSE) was developed in Python. The WSE uses a distributed messaging interface to communicate with ScanImage, the stimulus presentation computer, synchronization hardware, and behavioral monitoring systems (body and eye tracking). The WSE also integrates user-guided steps: when manual intervention is required (e.g., hardware adjustments), the system prompts the operator and records task completion. Upon completion of each experiment, the WSE aggregates all data streams and automatically initiates transfer to a centralized data repository.

#### Habituation to Mesoscope rig

Prior to the first imaging session, mice were habituated to the imaging rig under head fixation for 30 minutes. Habituation sessions were conducted under the same ambient conditions as experimental recordings (dim red light, imaging environment) but without visual stimulus presentation. These sessions allowed animals to acclimate to head fixation, the rotating disk, and the experimental setup prior to data collection.

During habituation, the mesoscope objective was aligned to be as close as possible to perpendicular to the cranial window to optimize imaging quality. Alignment was verified using an infrared (IR) viewer by directing the excitation beam onto the cranial window and confirming that the reflected signal returned to the objective. Stage coordinates (X, Y, R1 & R2 - objective rotation) were recorded to facilitate consistent field-of-view positioning and cell matching across subsequent imaging sessions.

#### Mesoscope imaging data collection

All experimental setup was performed under dim red illumination to preserve the reversed light–dark cycle; imaging was conducted in darkness. Mice were head-fixed on a freely rotating disk, allowing voluntary locomotion. During imaging, the mouse eye was positioned 15 cm from the display. The screen center was located 118.6 mm lateral, 86.2 mm anterior, and 31.6 mm dorsal relative to the right eye, aligning the display normal to the average gaze axis.

The disk surface was covered with removable foam (Super-Resilient Foam, McMaster) to reduce motion-related artifacts. Water-based ultrasonic gel was used as the immersion medium to minimize evaporation and leakage during imaging.

On the first imaging day, ISI-derived targeting maps generated for each animal were used to identify regions of interest (ROIs) in VISp and VISl. Target locations were verified by registering the ISI-derived targeting map, overlaid on a reference image of the cortical surface vasculature, to live epifluorescence images acquired under blue light illumination. Alignment was performed using superficial vascular landmarks (e.g., vessel branching patterns and intersections) across the 5 mm cranial window, enabling accurate localization of regions of interest and consistent targeting across imaging sessions.

Following this alignment, the cranial window was visualized under two-photon (2P) imaging. The live 2P surface image was compared to the ISI-targeting map and vasculature reference to define ROIs for each recording site (400 × 400 µm field of view; 512 × 512 pixels). For each ROI, a 2P reference image of the cortical surface was acquired.

Imaging planes were then positioned relative to the cortical surface at depths corresponding to cortical layers I (~0–100 µm), II/III (~100–300 µm), IV (~300–400 µm), and V (~400–500 µm), with exact depths adjusted based on cortical landmarks and image features. A reference image was acquired at each imaging plane to support subsequent field-of-view alignment and subsequent session cell matching.

After acquisition of reference images at the cortical surface and imaging depths, a z-stack centered on the imaging plane (±30 µm, 0.75 µm step size) was collected to assess cortical structure and estimate axial motion (see Quality Control, Z-axis stability). At the end of the first recording session, a widefield epifluorescence image of the cranial window is also acquired. This image is used for aligning and targeting the same field of views for successive imaging sessions.

For subsequent imaging sessions, previously defined imaging fields were re-identified using a stepwise alignment procedure to reproduce the field of view and imaging depth established during the initial imaging session.

1.  The mesoscope objective was first returned to the reference tilt (R1 and R2) and stage coordinates (x and y) established during habituation, providing an initial estimate of the imaging location.

2.  A live epifluorescence image of the cranial window was acquired and aligned to the reference epifluorescence image from the initial imaging session using superficial vascular landmarks to recover the targeted cortical regions.

3.  A two-photon image of the cortical surface was then acquired and matched to the corresponding surface reference image from the initial imaging session to refine field-of-view alignment.

4.  Finally, the imaging plane was adjusted in the x-, y-, and z-axes until cellular features and other anatomical landmarks matched those in the reference images acquired at the target imaging depth, enabling reliable field-of-view and cell matching across imaging sessions.

### Imaging parameters

After stabilizing the imaging plane, PMT gain and laser power were adjusted to maximize signal-to-noise ratio and dynamic range while limiting saturation (\<1000 saturated pixels per frame). A predefined power lookup table guided parameter selection. Signal intensity between planes was balanced by adjusting beam power while monitoring pixel intensity histograms.

Laser power was selected from the [depth-dependent lookup ranges](#table-mesoscope-laser-power).

:::{table} Mesoscope laser power lookup ranges by imaging depth.
:label: table-mesoscope-laser-power
:enumerated: false
:class: table-accent table-compact table-laser-power table-hover-source

| Depth from surface (µm) | Minimum power (mW) | Maximum power (mW) |
| ---: | ---: | ---: |
| 0-50 | 0 | 30 |
| 50-100 | 25 | 50 |
| 100-150 | 50 | 80 |
| 150-200 | 70 | 100 |
| 200-250 | 90 | 125 |
| 250-300 | 110 | 170 |
| 300-350 | 150 | 180 |
| 350-400 | 160 | 190 |
| 400-450 | 200 | 240 |
| 450-500 | 200 | 240 |
| 500-550 | 200 | 240 |
| 550-600 | 200 | 240 |
:::

Two-photon imaging data (512 × 512 pixels; 11 Hz per plane for multi-plane acquisitions), eye tracking (30 Hz), and behavioral video (30 Hz) were recorded simultaneously and continuously monitored. Recording sessions were approximately 60 minutes in duration, with total imaging sessions lasting up to 75 minutes including setup and calibration. Sessions were terminated early if animals exhibited signs of stress (e.g., excessive periocular secretion, abnormal posture) or if data quality was compromised by technical issues, including loss of synchronization between data streams, photomultiplier tube (PMT) signal instability, or dropped imaging frames.

A total of 15 mice were allocated for the 2-photon workflow. The Sequence & Motor cohorts each consists of 5 completed data sets with each mouse undergoing 8 imaging sessions. Additional sessions were acquired as needed to replace datasets that failed quality control. 5 mice were removed from the workflow due to health-related issues.

### Quality control for two-photon calcium imaging

Quality control metrics were evaluated after each session. Sessions failing any criterion were repeated.

1.  **Image saturation:** Initial frames were inspected to ensure fewer than 1000 saturated pixels and adequate use of the detector dynamic range.

2.  **Photobleaching:** Baseline fluorescence at the beginning and end of the session was compared; sessions with \>20% signal loss were excluded.

3.  **Targeting accuracy:** Imaging locations were registered to ISI-derived maps to confirm correct visual area targeting.

4.  **Z-axis stability:** Mean images from the first and last 5 minutes were compared to a post hoc z-stack (±30 µm, 0.75 µm steps) to estimate drift. Sessions with \>10 µm drift were excluded.

5.  **Animal well-being:** Behavioral videos were reviewed for signs of stress (e.g., excessive secretion, orbital tightening, abnormal posture). Animals exhibiting sustained stress responses were removed from the experiment.

6.  **Temporal synchronization:** Alignment across all recorded data streams was verified.

7.  **System integrity:** Data streams were assessed for hardware or software failures affecting data quality.

8.  **Motion artifacts:** Residual motion was evaluated after motion correction.

9.  **Interictal activity:** Full-field fluorescence traces (first 10,000 frames) were analyzed for abnormal transient events. Sessions with potential interictal activity were manually reviewed and excluded if necessary [@steinmetz2017aberrant].

Metrics used for each criteria are available on the AWS S3 bucket in a qc.json file

### Post-two-photon imaging spatial transcriptomics

A subset of mice that underwent mesoscope two-photon calcium imaging were subsequently processed for ex-vivo multi-round spatial transcriptomics to assign molecular cell types to functionally recorded neurons.

#### Perfusion

Following the in-vivo two-photon calcium imaging experiments, 8 *Snap25-IRES2-Cre; Oi4* mice (three from the sensorimotor cohort, five from the sequence cohort) were transcardially perfused with 4% paraformaldehyde in DPBS while maintaining an RNase-free environment. Whole brains were then collected following perfusion. Full details of these procedures are available on protocols.io [@allen2026perfusion].

#### Tissue sectioning, microdissection, and preparation

Following perfusion and fixation, brains were hemi-sectioned, embedded in 4% agarose, and sectioned tangentially to the cranial window at approximately 350 µm. Tissue was held in 70% ethanol at 4 °C between steps. The imaged field of view (FOV) was identified by comparing the two-photon images to the surface vasculature of the section, and the FOV was microdissected under a stereomicroscope using a printed sizing guide. Microdissected tissue was then index-matched in 80% 2,2'-thiodiethanol (TDE) and the surface vasculature was imaged on a spinning-disk confocal microscope (488 nm excitation, 20× objective, 100% laser power, 100 ms exposure).

#### Multi-round spatial transcriptomics

Microdissected FOV tissue was processed for multi-round spatial transcriptomics, with three rounds per sample. RNA was anchored overnight with MelphaX, and the tissue was then embedded in a TREx hydrogel and cleared overnight. Each round consisted of overnight probe hybridization at 6 nM followed by overnight amplification with the corresponding fluorophore-labeled hybridization chain reaction (HCR) hairpins. Each round of HCR included *Rn28s* imaged in the 405 nm channel (used for round-to-round registration and ROI segmentation), and the first round included counterstaining with SYTO 59 (1:750,000 in 1× PBS) to facilitate ROI segmentation. Gene targets for all three rounds are listed in the table below. Full details of these procedures are available on protocols.io [@campos2026mfish].

| Round | Alexa 405 (405 nm) | Alexa 488 (488 nm) | Alexa 546 (561 nm) | (594 nm) | Alexa 647 (638 nm) |
| --- | --- | --- | --- | --- | --- |
| Round 1 | *Rn28s* | *GFP*-B1 (GCaMP transcript) | *Slc17a7*-B2 | SYTO 59 | — |
| Round 2 | *Rn28s* | *Calb2*-B2 | *Npy*-B5 | — | *Pvalb*-B1 |
| Round 3 | *Rn28s* | *Gad2*-B1 | *Vip*-B3 | — | *Sst*-B2 |

Because these *Snap25-IRES2-Cre* mice express GCaMP pan-neuronally, *GFP* identifies neurons but not their molecular class and was not used for cell typing.

#### Lightsheet image acquisition

After each round, the gels were imaged on a ZEISS Lightsheet 7 microscope. Gelled samples were mounted on custom holders onto a coverslip with 20 µL of poly-L-lysine/Photo-Flo solution and equilibrated in 2× PBS in the sample chamber for 1 h prior to imaging. The center of the two-photon FOV was located on the sample, and a 5 × 5 tile grid (25 tiles, 5% overlap) was positioned with the FOV at its center. Z-stacks were acquired at 1 µm steps spanning the full thickness of the sample, using a W Plan-Apochromat 20×/1.0 Corr water-immersion objective ($n = 1.333$), 0.93× zoom, 30 ms exposure, and pivot scan enabled, giving a pixel size of 0.25 µm. Samples were illuminated from a single side with 405, 488, 561, and 638 nm lasers at 5–40% power; 594 nm was used in the first round only to image the nuclear stain SYTO 59 for segmentation. Raw tiles were stored as OME-Zarr, and all subsequent steps were run in the AIND Z1 processing pipeline on Code Ocean and AWS.

### SLAP2 dendritic imaging

Dual-color imaging of synaptic glutamate and somatic calcium in single neurons was performed using SLAP2. SLAP2 allows for simultaneous measurement of arbitrarily-shaped ROIs across two imaging planes. We recorded from Layer 2/3 pyramidal neurons in the visual cortex. We imaged from soma and several peri-somatic dendritic segments in one plane, and imaged several apical dendritic segments on the second plane, typically achieving recordings of \>100 synapses at \>200 Hz each. Imaging was motion stabilized by using SLAP2’s image-based online motion correction.

#### Acquisition of reference stacks and ROI selection

Prior to functional imaging, structural reference stacks were acquired for motion correction and ROI definition. For each imaging plane, a z-stack consisting of 21 optical sections spaced 1 um apart was collected, averaging 35--45 repeated acquisitions per section . One reference stack was centered on the soma and proximal dendrites, whereas the second stack was centered on apical dendritic regions.

Reference stacks were aligned during the imaging session and used to define imaging ROIs. ROIs were drawn manually encompassing dendritic segments containing visually identifiable spines and algorithmically refined to exclude dark background pixels. Restricting ROIs to dendritic shafts and spines reduces the number of imaged pixels and increases sampling rate.

The reference stacks were also used for online motion correction during functional imaging. Lateral (x-y) displacements were estimated by registering incoming data to the reference volumes and were used to update the DMD illumination patterns in real time. Axial (z) motion was compensated independently using a remote-focusing system, allowing ROIs to remain aligned to the targeted neuronal structures throughout the recording session.

(data-processing)=
## Data processing

### Neuropixels extracellular electrophysiology

Raw data was processed using the AIND ephys pipeline [@aind2026ephyspipeline] on the Code Ocean platform. In brief, the pipeline is implemented in Nextflow DSL2 and each probe was processed in parallel with the following steps:

- Preprocessing: including phase shift, highpass filter, bad channel detection and removal, common median reference

- Spike Sorting with Kilosort version 4

- Postprocessing: computing additional extensions (e.g., waveforms, spike amplitudes, PCA scores) and quality metrics

- Curation: applying quality-metric based thresholding and UnitRefine pre-trained classifiers [@jain2025unitrefine]

- Visualization and QC: generation of plots for quality control of raw and spike sorted data

For more details, please refer to [@buccino2026pipelines]

#### Identification of brain areas associated with Neuropixels nodes

After brains are processed in the imaging pipeline, neuroglancer ([https://neuroglancer-demo.appspot.com](https://neuroglancer-demo.appspot.com/)) is used to reconstruct probe tracks in the brain. Points are placed along the length of the probe track and are closely inspected to ensure annotation of the probe tip and each track is assigned to a particular day of recording.

Electrophysiology features recorded from neural probes are aligned with anatomical landmarks based on the Allen Mouse Brain Common Coordinate Framework (CCFv3) [@wang2020ccf]. For this, we use the IBL ephys alignment GUI ([https://github.com/AllenNeuralDynamics/ibl-ephys-alignment-gui](https://github.com/AllenNeuralDynamics/ibl-ephys-alignment-gui)). Based on firing rate, LFP power, as well as spike and LFP cross correlograms, we place reference lines delineating borders of areas. Through this procedure, we consistently align the top of the cortex (Layers 2/3, where we expect spiking activity) using cross correlograms. Other alignment locations such as white matter tracks, thalamus, and subcortical regions are only made when there are clear electrophysiological landmarks (i.e. a stark increase in firing rate for thalamus, a stark decrease in activity in white matter, etc). If features such as these are not present, the GUI’s probe track interpolation is accepted. Notably, this interpolation is accepted for cortical layer assignments between Layers 2/3 and the bottom of cortex. We also ensure that the channel assignments on the probe track are within 10% of the expected scaling factor.

#### Neuropixels interactive quality viewer

In addition to the static panels in [Figure 6](#fig-ecephys-qc-dashboard), the companion interactive viewer allows users to adjust QC metric thresholds and filter the full 192,273-unit pool across cohorts, contexts, mice, probes (A–F), and Allen CCFv3 anatomical hierarchies. Dedicated tabs provide interactive exploration of unit yield, metric distributions, depth and cortical-layer profiles (with optional alignment to either cortical entry or the estimated L1–L2/3 boundary), within-session firing-rate stability, pairwise metric relationships, and—across the 14 standard-oddball sessions—stimulus-aligned LFP/CSD depth profiles and spontaneous LFP frequency spectra.

(neuropixels-response-summaries)=
### Neuropixels mismatch-response summaries

Spike counts are aligned to each selected NWB interval row's display-synchronized `start_time`, accumulated in 2.5 ms bins, converted to spikes/s, and convolved with a causal exponential spike-density kernel with a 10 ms time constant and 10τ (100 ms) support, with a hidden 97.5 ms pre-window supplying the 39 bins a fully supported causal estimate needs at the displayed left edge. Standard-oddball and sensorimotor windows span −0.75 to 0.75 s, duration windows −1.5 to 1.5 s, and sequence windows −2 to 1 s so that both the substituted element and the element it is compared against are visible. The resulting native 2.5 ms SDF is retained for heatmaps, traces, and response-based sorting, while response-window values are computed separately from unsmoothed spike times over each row's recorded `start_time`–`stop_time`.

Standard-oddball events are matched to the same physical event in both standard-control C1 repeats, sequence events to sequential control C2, duration events to the same delay or omission in jitter control C3, and sensorimotor events to the same motor event in open-loop control C4. Sequence control baselines are borrowed from control block C1, and the control curve is drawn only inside the two matched comparison windows, as detailed in the responsiveness section below.

**Area** is the default row order: with **All areas**, units are grouped and labeled by canonical parent area in Allen graph order, collapsing cortical layers and hyphenated subdivisions while retaining already canonical areas. The other **All ... areas** selections group and label exact peak-channel CCF locations in Allen graph order, and selecting one exact area orders units by depth across contributing probes and labels the heatmap with its minimum and maximum depth. Rastermap 1.0 ordering [@stringer2024rastermap] is precomputed per event from the native mismatch-z-score SDFs over all MUA and SUA units with a usable baseline for that event: 1,801 to 2,848 per session, 58 to 72% of sorted units, of which 62 to 70% are displayed under default filters. Response-magnitude and time-to-positive-peak orders likewise stay fixed when the displayed value or unit filters change.

SST units have a positive 5 Hz optotagging response with Wilcoxon *p* < 0.05 and modulation index > 0.1; remaining units are classified from peak-to-valley duration as fast-spiking (≤0.4 ms, or ≤0.28 ms in thalamus) or regular-spiking, with striatal units assigned regular-spiking. These response-explorer definitions differ from the tagging and waveform gates in the WaveMAP analysis. **All sorted** retains selected MUA and SUA units irrespective of the three manuscript QC thresholds.

Heatmaps display mismatch or control SDFs, their difference, or baseline z-scores. Raw SDF heatmaps use a shared Greys-scale limit computed from both conditions. Baseline z-scores standardize each condition against its own 20 ms trial-baseline bins; z-score limits default to ±3 and can be adjusted from ±1 to ±6. **Area mean** averages equally across selected units with ±1 SEM across neurons, while **Individual unit** shows one unit's trial-mean SDF without an uncertainty band. The **Subtract baseline** control switches between baseline-subtracted and raw firing rates. Dashed guides mark the selected mismatch presentation onset and offset; sequence views additionally shade the preceding comparison element.

### Mesoscope two-photon calcium imaging

Raw two-photon calcium imaging data were processed using the AIND planar optical physiology pipeline (aind-pophys-pipeline v11 and v13; [https://github.com/AllenNeuralDynamics/aind-pophys-pipeline](https://github.com/AllenNeuralDynamics/aind-pophys-pipeline)) on the Code Ocean platform. The pipeline is implemented in Nextflow DSL2 and processes each imaging plane independently and in parallel through the following steps:

- Data conversion: For multiplane mesoscope data acquired with the dual-beam configuration, interleaved TIFF files were de-interleaved into individual imaging planes and stored as separate HDF5 timeseries using the aind-pophys-converter-capsule ([https://github.com/AllenNeuralDynamics/aind-pophys-converter-capsule](https://github.com/AllenNeuralDynamics/aind-pophys-converter-capsule)).

- Motion correction: Non-rigid (piecewise rigid) motion correction was performed on each plane using Suite2p [@pachitariu2016suite2p] ([https://github.com/MouseLand/suite2p](https://github.com/MouseLand/suite2p)), implemented in the aind-ophys-motion-correction capsule ([https://github.com/AllenNeuralDynamics/aind-ophys-motion-correction](https://github.com/AllenNeuralDynamics/aind-ophys-motion-correction)). Default parameters included a maximum registration shift of 10% of the field of view (maxregshift = 0.1), Gaussian spatial smoothing with σ = 1.15 pixels, a maximum non-rigid shift of 5 pixels per block (maxregshiftNR = 5), and a signal-to-noise threshold of 1.2 for block smoothing (snr_thresh = 1.2). Frames were processed in batches of 500.

- Decrosstalk: Because the dual-beam mesoscope acquires pairs of imaging planes with temporally offset excitation beams that are separated by analog demultiplexing, the incomplete capture of fluorescence decay within the 6.25 ns integration window produces approximately 10% inter-plane signal crosstalk. To correct this residual bleed-through, paired planes were identified from session metadata using the aind-ophys-group-planes capsule ([https://github.com/AllenNeuralDynamics/aind-ophys-group-planes](https://github.com/AllenNeuralDynamics/aind-ophys-group-planes)), and an independent component analysis (ICA)-based demixing algorithm was applied to the motion-corrected plane pairs using the aind-ophys-decrosstalk-roi-images capsule ([https://github.com/AllenNeuralDynamics/aind-ophys-decrosstalk-roi-images](https://github.com/AllenNeuralDynamics/aind-ophys-decrosstalk-roi-images)).

- Cell segmentation and trace extraction: Regions of interest (ROIs) corresponding to individual neurons were detected using a cell detection algorithm, implemented in the aind-ophys-extraction capsule ([https://github.com/AllenNeuralDynamics/aind-ophys-extraction](https://github.com/AllenNeuralDynamics/aind-ophys-extraction)).

  The default configuration used Suite2p's sparse detection mode (init = sparsery) with automatic diameter estimation (diameter = 0), a cell probability threshold of 0.0 (cellprob_threshold = 0.0), threshold scaling of 1, and a maximum overlap of 75% between ROIs (max_overlap = 0.75). For each detected ROI, a raw fluorescence trace was computed by averaging pixel intensities within the ROI footprint. Neuropil contamination was estimated from a surrounding annular region and subtracted using a neuropil correction coefficient determined by minimizing the mutual information between the corrected trace and the neuropil signal. Suite2p's built-in classifier was used to provide an initial cell/non-cell classification for each ROI.

- ROI classification: Following extraction, a GPU-accelerated ROI classification step was applied to each imaging plane using a pre-trained classifier (aind-ophys-classifier capsule). The classifier, trained using the ROICaT framework (Region Of Interest Classification and Tracking; [https://github.com/richiehakim/ROICaT](https://github.com/richiehakim/ROICaT)), categorized each detected ROI as a cell or non-cell based on learned spatial features. The classification results were stored in a separate classification.h5 file for each plane and used to label ROIs in the final NWB output.

- ΔF/F computation: Baseline-corrected fluorescence traces (ΔF/F) were computed from the neuropil-corrected traces using the aind-ophys-dff capsule ([https://github.com/AllenNeuralDynamics/aind-ophys-dff](https://github.com/AllenNeuralDynamics/aind-ophys-dff)). The algorithm proceeded as follows: (1) the noise standard deviation σ was estimated using the median absolute deviation (MAD) method; (2) an initial baseline b was estimated; (3) active frames were identified as outliers exceeding b + 3σ and masked; (4) the baseline fluorescence F₀ was obtained by median-filtering the trace over a 60 s sliding window using only inactive frames, with interpolation across masked segments; (5) ΔF/F was computed as (F − F₀) / F₀. A short window of 3.333 s was used for local noise estimation, and the inactive percentile was set to 10.

- Event detection: Deconvolved neural events were extracted from the ΔF/F traces using the OASIS algorithm [@friedrich2017fast]; ([https://github.com/j-friedrich/OASIS](https://github.com/j-friedrich/OASIS)), implemented in the aind-ophys-oasis-event-detection capsule ([https://github.com/AllenNeuralDynamics/aind-ophys-oasis-event-detection](https://github.com/AllenNeuralDynamics/aind-ophys-oasis-event-detection)). OASIS performs nonnegative deconvolution of calcium fluorescence traces to infer the underlying spike-related activity, modeling the calcium dynamics as an autoregressive process with an exponential decay kernel. The decay time constant, baseline, and sparsity penalty (Lagrange multiplier for the noise constraint) were automatically estimated from the data's autocovariance. The outputs include the inferred deconvolved activity (event rates), the denoised fluorescence trace, and the estimated model parameters for each ROI.

### Post-two-photon spatial transcriptomics processing

#### Radial correction

The detection optics produce a small radial (barrel-type) distortion at the tile periphery. Each tile plane was resampled with a piecewise-linear radial warp using the aind-z1-radial-correction capsule ([https://github.com/AllenNeuralDynamics/aind-z1-radial-correction](https://github.com/AllenNeuralDynamics/aind-z1-radial-correction)), alongside flatfield correction using aind-flatfield-correction ([https://github.com/AllenNeuralDynamics/aind-flatfield-correction](https://github.com/AllenNeuralDynamics/aind-flatfield-correction)). Pixels within a cutoff radius $r_c$ of the tile center were unchanged; beyond it, a pixel at radius $r$ was mapped to

$$
r' = r + (r - r_c)\frac{s}{r_{\max} - r_c},
$$

with $r_c = 0.5$ of the half-width, a corner shift $s = 4.3$ pixels at the maximum radius $r_{\max}$, and linear interpolation (`scipy.ndimage.map_coordinates`, order 1). The same warp was applied to every channel and plane.

#### Camera alignment

Channels recorded on different cameras are offset and slightly scaled relative to each other. The camera transform was estimated between spectrally adjacent channel pairs using the aind-z1-camera-alignment capsule (v1.0.0; [https://github.com/AllenNeuralDynamics/aind-z1-camera-alignment](https://github.com/AllenNeuralDynamics/aind-z1-camera-alignment)). Within each tile, blobs were detected in both channels by difference of Gaussians ($\sigma = 1\text{--}2$ pixels), matched, and a 2-D affine transform was fitted by RANSAC [@fischler1981ransac] (residual threshold 1 pixel, minimum sample 5, up to 5,000 trials). The per-tile estimates were combined into one inlier-weighted affine per channel pair and applied to every tile of that channel. Transforms were chained across adjacent channels (488 → 561 → 638 nm) so that every spot channel shared one frame; the 405 nm channel was registered to the spot channels through stitching rather than through this step.

#### Tile stitching

Tiles were aligned on the 405 nm channel in two stages using the z1-ph-corr-bigstitcher capsule (alignment v1.2.7; block affine from release 1296164; [https://github.com/AllenNeuralDynamics/z1-ph-corr-bigstitcher](https://github.com/AllenNeuralDynamics/z1-ph-corr-bigstitcher)). First, starting from the stage coordinates, pairwise shifts between overlapping tiles were measured by phase correlation and resolved into one transform per tile by global optimization in BigStitcher [@horl2019bigstitcher] ([https://github.com/JaneliaSciComp/BigStitcher](https://github.com/JaneliaSciComp/BigStitcher)), discarding weak or inconsistent links. Because phase correlation yields a single translation per seam, small rotations, scales, and shears between tiles remain. This placement was therefore refined with local measurements: blocks along every seam were phase-correlated, unreliable measurements were rejected, and one robust, regularized near-identity affine correction was fitted per tile. The refined placement was adopted only if it reduced the residual on held-out seam blocks; otherwise the BigStitcher placement was kept. On two 5 × 5 mosaics, refinement reduced the median seam error from 0.78 to 0.33 µm and from 0.53 to 0.18 µm. The tile corrections were composed with the camera and stitching transforms, so each channel was resampled only once, at fusion.

#### Fusion

The aligned tiles of every channel were fused into one volume per channel with BigStitcher-Spark ([https://github.com/JaneliaSciComp/BigStitcher-Spark](https://github.com/JaneliaSciComp/BigStitcher-Spark); affine fusion) on Amazon EMR and written as a multiscale OME-Zarr pyramid (level 0 at the acquisition voxel size, 0.245 × 0.245 × 1 µm). The fused images (`image_tile_fusing/fused/channel_<λ>.zarr`) served as input to segmentation, round-to-round registration, and spot detection.

#### Segmentation

Cell bodies were segmented in 3-D in the fused round-1 volume with Cellpose [@stringer2021cellpose] ([https://github.com/MouseLand/cellpose](https://github.com/MouseLand/cellpose); generalist `cyto` model), using the 405 nm *Rn28s* channel as the cytoplasmic input and the 594 nm SYTO 59 channel as the nuclear input, on data downsampled approximately 4-fold in XY to near-isotropic (~1 µm) voxels. Because whole volumes do not fit in GPU memory, Cellpose was run block-wise using the aind-large-scale-cellpose capsule ([https://github.com/AllenNeuralDynamics/aind-large-scale-cellpose](https://github.com/AllenNeuralDynamics/aind-large-scale-cellpose)), with intensity normalization computed once over the whole volume and blocks overlapping by twice the mean cell diameter so that no cell was cut at a block boundary. The resulting label volume was upsampled by nearest-neighbor interpolation to the fused grid (0.245 × 0.245 × 1 µm). Every segmented cell, neuronal or not, received a label serving as its `cell_id` in all downstream tables.

#### ROI quality classification

Automatic segmentation of dense tissue produces fragments, merged cells, and out-of-focus objects. Every segmented object was therefore classified by a 3-D ROI-quality classifier using the capsule-3D-FISH-ROI-classifier capsule ([https://github.com/AllenNeuralDynamics/capsule-3D-FISH-ROI-classifier](https://github.com/AllenNeuralDynamics/capsule-3D-FISH-ROI-classifier)) into four classes: `good`, `bad_ok` (usable with minor errors), `bad`, and `merged`. Each object was assigned the class of highest predicted probability.

#### Round registration and label propagation

Each later round was registered to round 1 on the shared 405 nm (*Rn28s*) channel, with round 1 as the moving image so that later-round images and their spots were never resampled, using the `aind-hcr-r2r-registration` pipeline (`aind-hcr-r2r-registration-capsule` release v2.0), BigStitcher (v2.5.3; [https://github.com/JaneliaSciComp/BigStitcher](https://github.com/JaneliaSciComp/BigStitcher); `multiview-reconstruction` v7.0.7), and bigstream ([https://github.com/JaneliaSciComp/bigstream](https://github.com/JaneliaSciComp/bigstream)). A global affine alignment was followed by progressively finer block-wise affine refinements, each estimated from difference-of-Gaussians interest points matched between rounds by geometric descriptors and RANSAC [@preibisch2010bead], and the block transforms were blended into a smooth displacement field. The round-1 segmentation was warped through this field with nearest-neighbor interpolation so that every round shared the same cell labels.

#### Spot detection

Spots were detected independently in each spot channel of the fused image using the aind-z1-spot-detection capsule ([https://github.com/AllenNeuralDynamics/aind-z1-spot-detection](https://github.com/AllenNeuralDynamics/aind-z1-spot-detection)) and aind-spot-get-multichannel ([https://github.com/AllenNeuralDynamics/aind-spot-get-multichannel](https://github.com/AllenNeuralDynamics/aind-spot-get-multichannel); Code Ocean pipeline `aind-hcr-spot-detection-pipeline`, with Parquet spot tables cached via `hcr-cache-spot-table`), restricted to segmented cells (round 1: the segmentation; later rounds: the propagated round-1 labels). Images were filtered with a Laplacian of Gaussian ($\sigma_{zyx} = 1.8, 1, 1$ voxels) [@marr1980edge; @raj2008mrna], and spots were identified as local maxima of the filtered image above fixed response and raw-intensity thresholds, identical across all channels and rounds. Nearby candidates were merged, and each spot was localized to sub-voxel precision with an iterative Gaussian-mask estimator [@thompson2002precise]. For every spot, background-subtracted intensity was recorded in every channel of the round as input to downstream steps. Each spot was assigned to the cell whose label it fell in, and spots were counted per cell and gene to construct the cell × gene table using hcr-unmix-to-cells ([https://github.com/AllenNeuralDynamics/hcr-unmix-to-cells](https://github.com/AllenNeuralDynamics/hcr-unmix-to-cells)). Two filters were applied: *Slc17a7* spots, whose dense expression in excitatory neurons spills into neighboring cells, were counted only above a minimum intensity, and per-cell counts below 5 were set to zero for every gene. Only cells of ROI-quality class `good` or `bad_ok` were analyzed.

#### Ophys–HCR co-registration

Each ophys ROI was mapped to a segmented HCR cell through the in-vivo cortical z-stack using the Code Ocean pipeline `HCR FOV Direct` (`ophys-zstack-to-fov`, `hcr-fov-direct-coreg`, `hcr-fov-direct-coreg-dispatch`, and `hcr-fov-direct-coreg-aggregate`), `2p-3DFISH autocoreg` (`2p2fish`), and SciPy [@virtanen2020scipy] (Powell optimization, `linear_sum_assignment`, and `RBFInterpolator`). The mean image of each imaging plane was first located in the z-stack by normalized cross-correlation and registered to its best-matching plane (`ophys-zstack-to-fov`). The z-stack was registered to HCR round 1 by matching segmented cells between the two volumes (`2p-3DFISH autocoreg`), and a thin-plate-spline map fitted to the matched cells near each plane carried the plane into the HCR volume. This starting pose was refined against the HCR data by fitting an axial tilt and an in-plane affine transform that maximized the overlap between the ophys ROI masks and the HCR segmentation; the HCR *GFP* image, which was not used in the fit, served as an independent check [@powell1964efficient].

ROIs were then assigned one-to-one to HCR cells by maximizing mask overlap (intersection over union, IoU) using the Hungarian algorithm [@kuhn1955hungarian]. Each pair received a confidence tier (`high`, `medium`, or `low`) from its IoU, its margin over competing cells, and the consistency of its offset with those of neighboring confident pairs; ROIs whose soma lay just above or below the fitted HCR plane were assigned in a second, stricter pass. Sessions were processed independently against the same HCR volume and merged into one identity per HCR cell (captured in the AIND data asset `openscope_fov-direct-coreg_2026-11-17_23-32-20`). In one sample, 1,215 HCR cells were matched across nine sessions and three planes (608 high, 415 medium, and 192 low confidence).

#### Cell typing

Cells were typed from per-cell spot counts for cells of ROI-quality class `good` or `bad_ok` (68,194 cells in mouse 839909) using hcr-unmix-to-cells ([https://github.com/AllenNeuralDynamics/hcr-unmix-to-cells](https://github.com/AllenNeuralDynamics/hcr-unmix-to-cells)), aind-hcr-qc ([https://github.com/AllenNeuralDynamics/aind-hcr-qc](https://github.com/AllenNeuralDynamics/aind-hcr-qc)), and scikit-learn [@pedregosa2011scikit] (Gaussian mixtures, k-means, and silhouette scores [@rousseeuw1987silhouettes]). Counts below 5 were set to zero, and for each marker gene a positive/negative threshold was set by a two-component Gaussian mixture model on $\log_2(\text{count} + 1)$ [@pedregosa2011scikit]; the *Gad2* threshold was refitted on cells positive for another inhibitory marker, where its positive mode is well defined. Cells positive for any of *Pvalb*, *Sst*, *Vip*, *Npy*, or *Gad2* and carrying at most 150 *Slc17a7* spots were classified as inhibitory, and the remaining *Slc17a7*-positive cells as excitatory. Inhibitory cells were assigned to the *Pvalb*, *Sst*, or *Vip* subclass by the marker they exceeded by the largest factor, or otherwise to a remaining class labeled *Lamp5* (the panel has no *Lamp5* probe, so this class is defined by exclusion) [@tasic2018shared]. Within each subclass, subtypes were defined by k-means clustering of $\log(1 + \text{count})$ of *Calb2*, *Npy*, *Pvalb*, *Sst*, and *Vip*, and named after their most distinguishing gene. In one sample, 7,350 cells were inhibitory and 56,625 excitatory.

### SLAP2 glutamate imaging

#### Post-hoc motion correction

Images were generated with an 80 Hz query timebase, and aligned using a custom algorithm (MultiRoiRegistration; [AllenNeuralDynamics/GIAnT-MATLAB (2026)](https://github.com/AllenNeuralDynamics/GIAnT-MATLAB)), as conventional motion correction algorithms are unstable when correcting motion in thin strip fields of view (Pnevmatikakis & Giovannucci, 2017). Our algorithm was implemented in MATLAB. In brief, the algorithm first initializes a template by using NoRMCorre (Pnevmatikakis & Giovannucci, 2017) to align 42 evenly-spaced frames throughout a trial. Each frame is then aligned against the template by finding the X and Y displacement that yields the maximum cross-correlation among imaged pixels. The pixel values and template values are square root transformed as variance stabilizing technique. Subpixel shifts are determined by fitting a 2-dimensional quadratic to the cross-correlation function around the maximum. With the displacement estimate, a motion corrected frame is generated by linear interpolation, weighted by the freshness of each contributing observation. The motion corrected frame is then averaged into the template to dynamically update it as frames become aligned.

#### Source extraction

Source extraction was performed with a custom algorithm (SILo; [AllenNeuralDynamics/GIAnT-MATLAB (2026)](https://github.com/AllenNeuralDynamics/GIAnT-MATLAB)), implemented in MATLAB. This algorithm takes advantage of the fact that glutamate release events are spatiotemporally sparse. Specifically, we take inspiration from superresolution localization microscopy methods (Lelek et al., 2021; Chen et al., 2025) to precisely identify source locations despite the reduced effective resolution produced by the integration over pixels. We model a single event as having a spatiotemporal profile of a small Gaussian dot (standard deviation of $1.33$ pixels) modulated over time by a decaying exponential of a time constant matched to the glutamate indicator (for iGluSnFR4f we use a decay constant of $\tau = 20$ ms). We perform event detection by convolving this shape with the movie to identify local maxima in space and time (i.e., a 3D matched filter). These events are weighted by their intensity in the filtered movie and aggregated into a summary image, which we term the *activity image*. The activity image shows localized densities around active sources. We then identify the centroids of these densities by fitting each to a symmetric Gaussian to establish the location of each synapse. As a final step, we use the established source locations as the initialization for constrained non-negative matrix factorization to fine tune the spatial profiles and extract their corresponding time traces.

### SLAP2 voltage

The source-extraction procedure above applies to glutamate imaging. Processing
details for SLAP2 voltage recordings are not specified here.

The Neuropixels source assets were revised upstream in August 2026; pinned asset
IDs and checksums are retained in provenance. Filtering a Rastermap view retains
a subsequence of its fixed order and does not recompute the embedding.

(recording-display-methods)=
### Representative recording displays

Representative raw-data excerpts from one public session per modality are shown
with their extracted sources and activity traces. Source sessions are Neuropixels
[ecephys_830846_2026-03-09_10-32-54](https://open.quiltdata.com/b/aind-open-data/tree/ecephys_830846_2026-03-09_10-32-54/) ([DANDI:001637](https://dandiarchive.org/dandiset/001637/draft/files));
mesoscope [multiplane-ophys_832700_2026-01-29_11-18-09](https://open.quiltdata.com/b/aind-open-data/tree/multiplane-ophys_832700_2026-01-29_11-18-09/) ([DANDI:001768](https://dandiarchive.org/dandiset/001768/draft/files));
and SLAP2
[796630_2025-08-28_14-25-34](https://open.quiltdata.com/b/aind-open-data/tree/796630_2025-08-28_14-25-34/) ([DANDI:001424](https://dandiarchive.org/dandiset/001424/draft/files)).

Neuropixels views contain 100 ms of calibrated, unaveraged 30-kHz voltage from
96 regularly spaced contacts in the raw AP acquisition stream supplied to spike
sorting. The AP samples are not median-corrected in the acquisition overview,
so common-mode fluctuations across contacts remain visible as vertical stripes.
The extraction view overlays sorted spikes on common-mode-corrected AP voltage.
Sampled areas are listed above each probe, with CCF regions and layers available
for every probe in the interactive display.

Mesoscope views use unprocessed 512 × 512 ScanImage channel frames. Static stills
are independently stretched to their 1st–99.5th max-channel percentiles and shown
in grayscale. Overlapping raw-image cards retain exposed labels and image strips,
with narrow white gaps separating probes or planes. Optical contrast is scaled
independently for display and does not support intensity comparisons across
modalities. The interactive contrast control applies black-referenced display gain.

SLAP2 acquisition overviews use a reference-stack maximum projection at each
of two remote-focus depths below pia: 91 µm for DMD1 and 123.75 µm for DMD2.
The projections are spatially downsampled by two and contrast-scaled between
their 1st and 99.8th percentiles with gamma 0.6. The six raster-region masks per
plane define the cyan acquisition bands, not fluorescence intensity or
extracted-source segmentation. Projection and mask are transposed together from
their stored portrait representation to native acquisition orientation, with
blank reference padding cropped identically from both layers. The bands contain
every displayed raw-sample location across all 60 frames of each committed raw
movie; their pixel indices agree with the acquisition-plan pixel-replacement
maps without an additional offset.

Interactive SLAP2 raw views map native sparse detector samples onto
acquisition-plan superpixels and reduce the 1280 × 800 raster by 2× spatial
maximum pooling. The resulting 640 × 400 lossless grayscale frames retain the
native orientation, with the fast-scanning x axis horizontal. Each displayed
frame comes from one acquisition cycle; unsampled pixels are black, with no
structural reference or temporally averaged image blended into the raw signal.
The two detector channels are displayed separately, with a fixed 1st–99.5th
percentile contrast range per clip. Microscopy playback uses elapsed time within
each four-second excerpt. Raw pixels are shown without segmentation overlays,
because raw and registered images occupy different coordinate systems.

The imaging extraction panels show the complete NWB segmentation over registered
reference images. The somatic band in the SLAP2 DMD1 panel is marked from the
saved user-drawn `soma` ROI, verified against the processing-summary mask. Static
activity traces use ten activity-bearing filters sampled evenly across filter
order, with colors matching the source maps and shared within-modality scales.
Traces span 12 s for Neuropixels (spikes/s) and 30 s for imaging (delta F/F, %);
SLAP2 trace samples are approximately 200 Hz. White bars in the Neuropixels
acquisition and extraction panels indicate 20 ms and 1000 µm; imaging bars
indicate 50 µm for mesoscope and 25 µm for SLAP2. These are display-only
adjustments, not changes to extracted signals.

Behavioral running metrics use 50 ms bins, with negative velocity set to zero
before summarization. SLAP2 encoder values are converted to cm/s using the pinned
acquisition convention of 8192 counts/revolution, an 8.255 cm disc radius, and a
2/3 effective running radius. Each camera image is independently illuminated using
its 1st–99th luminance percentiles and a bounded gamma that maps median luminance
to 35%, with exact parameters retained in provenance. Behavior-camera video is
range-streamed from the public `aind-open-data` S3 bucket. For Neuropixels and
mesoscope sessions, NWB running speed and stimulus rows share the sync-file clock
with 100-kHz camera exposure/readout edges; reported dropped frames are removed
before mapping hardware frame indices to MP4 presentation time. SLAP2 camera
frames use per-frame Harp timestamps on the acquisition clock.

(registered-movie-excerpts)=
### Registered movie excerpts for source visualization

Movie excerpts displayed beneath segmentation masks were taken from the
processed source recordings, not reconstructed from extracted traces. Mesoscope
clips use the motion-corrected, decrosstalked HDF5 movies. Extraction verifies
that their ROI masks match the pinned NWB masks pixel-for-pixel and that their
frame counts and initial trace values agree with the NWB data. SLAP2 clips use
the registered 80 Hz TIFF movies and their saved alignment records; the
processing-summary mean images must match the pinned NWB reference images,
including missing pixels. The green-channel TIFF frames are transposed into
the same display coordinates as the SLAP2 source masks.

Four-second excerpts are stored as lossless WebP sprite sheets, with spatial
downsampling by two and display contrast set from the 1st and 99.5th percentiles
across each excerpt. Mesoscope retains each recorded frame; SLAP2 samples the
registered movie at 10 Hz. The movie and activity inspector show separate
elapsed-time windows. Source identities, frame indices, recorded timing,
coordinate transforms, decoded-frame checksums, and sprite checksums are
committed with the movie manifest. Routine figure builds validate and use these
local excerpts without downloading primary data.

(pupil-running-response-summaries)=
### Pupil and running event summaries

Pupil and running traces use the same selected context and matched-control
stimulus-table rows, align to each row's display-synchronized `start_time`, and
span −2 to 4 s. Standard-oddball trials use the complete recorded preceding
interstimulus interval as baseline, sequence trials use the preceding sequence
element, and sensorimotor trials use the preceding 343 ms of visual flow. To
exclude the manipulated delay, duration trials use the earlier unmanipulated
interval from row i−2 `stop_time` to row i−1 `start_time`, matching Figure 11.
Standard-oddball events are matched to the same physical event in both repeats
of standard control C1, sequence events to sequential control C2, duration events
to the same delay or omission in jitter control C3, and sensorimotor events to the
same motor event in open-loop control C4. Scalar responses use the display-recorded
stimulus interval from `start_time` through `stop_time` for standard-oddball,
sequence, and sensorimotor events. Duration responses use the following commanded
interstimulus interval from 0.343 s through 0.343 s plus that row's `Delay`, relative
to `start_time`.

Pupil area was masked during likely blinks with 100 ms padding; nonfinite and
nonpositive ellipse fits were rejected; isolated one- to three-sample outliers
exceeding three rolling standard deviations in a 3 s window were linearly
interpolated. Pupil percent-change traces use each trial's median baseline.
Running comes from the NWB processed running-speed series in cm/s; negative
velocities are set to zero to report forward speed, and baseline-change traces
subtract each trial's mean baseline speed. Non-increasing running timestamps are
discarded only when they comprise at most 0.1% of the source series. Both signals
are linearly sampled on a common 20 Hz grid without any temporal filtering, and
interpolation across gaps longer than 200 ms is prohibited. Valid trials require
at least 80% of the expected native samples in the baseline and 75% coverage across
both the complete peri-event trace and response window.

Trials are averaged within session, paired event and control session means are
averaged within mouse, and mice are the population sampling unit. Baseline-change
summaries show pupil percent change and running Δ cm/s; raw source diagnostics
show pupil px² and forward speed for one mouse. Individual traces show means
±1 SEM across valid trials; repeated sessions are combined within mouse.
Population trace bands show ±1 SEM across mice, while response-window effect bars
retain 95% mouse-bootstrap intervals. Mouse 830846's duration running panel is
explicitly unavailable because that NWB contains no processed running series.
SLAP2 duration pupil responses are marked unavailable because each event or
control retained fewer than three valid trials or less than 10% of presented
trials after pupil quality control; running remains independently displayed where
its source coverage is sufficient.

(sensorimotor-running-inclusion)=
### Sensorimotor running inclusion

The sensorimotor block is a closed-loop visuomotor paradigm in which optic flow is
generated by the animal's own locomotion and a mismatch transiently decouples the
two. A stationary animal generates no flow, so there is nothing to decouple;
running gating is therefore a validity requirement. Forward speed comes from the
NWB processed running series at 60 Hz in cm/s, with negative velocities set to zero.
Both Neuropixels and mesoscope package the sensorimotor interval table and running
series identically. A trial qualifies as running only when mean forward speed
reaches the threshold in both the 343 ms pre-event baseline window and the mismatch
window. Requiring only the mismatch window would admit trials in which the animal
began moving in response to the event. Each window contains at least 20 native
samples. Block statistics span the full sensorimotor block, and block running
fractions use a strict comparison, consistent with the other running summaries.

The saved session summaries have a median block mean speed of 1.57 cm/s overall,
2.35 cm/s for mesoscope and 1.00 cm/s for Neuropixels. At the 5 cm/s gate, the
strongest mesoscope session, 843000, retains 35, 34, 35, and 35 trials across the
four event types. Neuropixels 848387 retains 137 of 140 trials with 33 in its
weakest event type, and 830794 retains 124 with 29. In contrast, 830846, used in
the previously released Figure 10, averages 1.12 cm/s with a median of 0.00 and
retains 2, 4, 4, and 4 trials; Figure 11 therefore uses mouse 830794. Availability
is per event type rather than per session: 832691 falls below the minimum only
for motor halt, and 830849 falls below it for motor omission and the 45° change
while clearing motor halt and the 90° change. The matched open-loop control
contributes only 8 trials per mismatch type, 32 in total, so every session is
trial-limited on the control side. SLAP2 is not included in this NWB-based
summary because its running data is packaged as Harp encoder files on project S3
and requires wheel calibration and stimulus alignment.

### NWB data packaging

#### Eye tracking

At different points in each modality’s respective pipelines, eye tracking information is extracted from the raw behavior videos. A standardized capsule, aind-capsule-eye-tracking ([https://github.com/AllenNeuralDynamics/aind-capsule-eye-tracking](https://github.com/AllenNeuralDynamics/aind-capsule-eye-tracking)) was built for fitting ellipses to the pupil, eye (visible perimeter of the eyeball), and corneal reflection of the right eye, based on points tracked using the open source software DeepLabCut ([Mathis et al. 2018](https://www.nature.com/articles/s41593-018-0209-y)). DeepLabCut, which uses a pre-trained ResNet 50 deep residual network, was used to track (up to) 12 points along the perimeters of the eye, pupil, and corneal reflection. Ellipses were then fit to the tracking points and the ellipse fit parameters were saved to disk. Validation against hand-annotated ‘ground truth’ frames confirmed that a single ‘universal’ model, trained on a broad selection of data samples, robustly generalized on held-out data across different physiology rigs and individual animals

The processed NWB outputs retain the center coordinates, semi-axis dimensions,
rotation angle, raw and cleaned area, frame index, and timestamp for the pupil,
corneal-reflection, and eye-perimeter fits, together with likely-blink flags.
Neuropixels and mesoscope eye-camera frames are aligned to these outputs using
camera-exposure edges from the session sync files. SLAP2 uses packaged camera-frame
indices and aligned Harp timestamps. The synchronized source videos and fits are
available with the released data for each modality.

The interactive visualization also provides an optional display-time cleanup for
isolated fit artifacts; this does not alter the released NWB values. For each fit
parameter, a sample is compared with the median and scaled median absolute deviation
of up to the previous 50 processed samples. Isolated runs of one to four samples with
an absolute robust z score greater than 3 are replaced by linear interpolation, while
likely-blink periods reset the baseline and are not interpolated across. SLAP2 eye
tracking is substantially noisier than the other modalities, consistent with
interference from illumination and whiskers in the eye-camera view. The SLAP2 values
are released as processed in the public NWBs, with acquisition and processing
improvements anticipated in future releases.

#### Synchronized Stimulus Table Generation - Ephys

The alignment of stimulus information to the electrophysiology recording is done using the legacy version of the aind-metadata-mapper ([https://github.com/AllenNeuralDynamics/aind-metadata-mapper/tree/legacy](https://github.com/AllenNeuralDynamics/aind-metadata-mapper/tree/legacy)) requires two input files: a sync file (HDF5, .sync) containing a binary counter sampled at approximately 100 kHz, where each bit encodes the state of a labeled digital line, and a stimulus pickle file (.stim.pkl) containing the intended stimulus parameters and timing as programmed by the stimulus control software (CamStim [https://github.com/AllenNeuralDynamics/camstim](https://github.com/AllenNeuralDynamics/camstim)). The pickle file stores, for each stimulus block, a sweep table of parameter values (e.g., orientation, contrast, spatial frequency), an array of sweep frame indices in stimulus-local coordinates, and a display sequence specifying when each block was presented in seconds relative to session start.

Frame times are extracted from the sync file using two digital lines: the vsync line (stim_vsync), whose falling edges mark nominal monitor frame boundaries, and the photodiode line (stim_photodiode), which records the output of a photodiode affixed to the stimulus monitor that toggles state every 60 frames. Because the photodiode signal reflects actual light output, it captures true frame timing including irregular refresh intervals that the vsync signal does not. The alignment procedure detects all photodiode transitions, trims pulses outside the vsync range, corrects for missing or spurious edges, and then allocates individual frame timestamps within each 60-frame photodiode interval using a trimmed-mean estimate of frame duration. Clock counter rollovers are detected and corrected by adding 2^32 offsets where negative intervals appear. The result is a one-dimensional array of frame times in seconds on the sync clock, one entry per monitor frame, with sub-millisecond precision.

To map stimulus parameters onto these frame times, each stimulus block's display sequence is converted from seconds to global frame indices using the monitor frame rate and pre-blank duration recorded in the pickle file. The stimulus-local sweep frame indices are then shifted into the global frame domain by apply_display_sequence(). Finally, convert_frames_to_seconds() indexes into the photodiode-corrected frame time array to assign each sweep a start time and stop time in sync-clock seconds. The output is a single stimulus table (saved as a CSV) in which each row corresponds to one stimulus sweep, with columns for start time, stop time, start frame, end frame, stimulus name, and all associated stimulus parameters. Gaps between stimulus blocks are filled with rows labeled as spontaneous activity.

#### Synchronized Stimulus Table Generation - Mesoscope

The mesoscope alignment uses the same, aind-metadata-mapper ([https://github.com/AllenNeuralDynamics/aind-metadata-mapper](https://github.com/AllenNeuralDynamics/aind-metadata-mapper)) and the same two input files: a sync file containing digital line states sampled at approximately 100 kHz, and a stimulus pickle file containing the programmed stimulus sweep parameters and timing. The processing diverges from the ephys pipeline in how frame times are derived from the sync data.

Rather than using the photodiode to reconstruct per-frame timing, the mesoscope pipeline takes the falling edges of the vsync line as the base frame times directly. The photodiode is instead used to measure the delay between when the computer issues a vsync signal and when the monitor actually displays the frame. This is done by extract_frame_times_with_delay(), which detects a characteristic three-pulse photodiode pattern marking stimulus onset and offset, then computes, for each photodiode transition in between, the difference between the photodiode rising edge and the nearest vsync falling edge. The median of these per-pulse delays — typically around 35.6 ms — is added uniformly to all vsync-derived frame times. If the measurement is unreliable (standard deviation exceeding 2 ms, or missing data), a hardcoded fallback delay of 0.0356 seconds is applied instead.

Once delay-corrected frame times are established, the mapping from stimulus sweeps to seconds proceeds identically to the ephys case: display sequences are converted to global frame indices, local sweep frames are remapped into the global domain, and frame indices are converted to seconds by lookup in the frame time array. The mesoscope pipeline produces two output tables. The primary table uses the delay-corrected frame times and is appropriate for analyses correlating neural calcium signals with stimulus events, since both the imaging and the stimulus share the same monitor display latency. The secondary table uses raw vsync times without the delay correction, which is useful for analyses tied to hardware trigger signals. Both tables have the same columnar structure: one row per sweep, with start time, stop time, frame indices, stimulus name, and stimulus parameters.

#### SLAP2 synchronization

SLAP2 imaging, visual-stimulus, running-wheel, and camera timing were synchronized using signals recorded by the HARP Behavior device. The synchronization and packaging implementation is contained in the [SLAP2 NWB packaging capsule](https://codeocean.allenneuraldynamics.org/capsule/11f8d942-a12c-44b5-84db-d084164294d1/tree) and its source repository ([AllenNeuralDynamics/slap2_packaging_nwb](https://github.com/AllenNeuralDynamics/slap2_packaging_nwb)). HARP records the analog photodiode and wheel-encoder channels, the primary-plane SLAP2 cycle-clock digital input, SLAP2 trial-start and trial-end pulses, and grating-presentation pulses. All of these timestamps are placed on a common session time base by subtracting the timestamp of the first SLAP2 start pulse.

Stimulus parameters and durations are read from the stimulus-control orientation table and paired in order with the HARP grating-presentation pulse times. A discrepancy of at most three records is treated as an acquisition-boundary mismatch and resolved by removing unmatched leading records from the longer sequence; larger discrepancies cause packaging to fail. Each presentation start time is taken from its normalized HARP pulse, its stop time is calculated from the programmed duration, and the presentation is associated with the SLAP2 trial whose start and end pulses contain it. Presentations are then separated by stimulus block type and stored as NWB `TimeIntervals` tables with the synchronized start and stop times, trial index, and stimulus parameters.

Fluorescence samples are synchronized at finer resolution using the primary-plane cycle clock and the scan-line index associated with every extracted sample. Rising edges of the HARP cycle-clock signal define the start of each DMD1 imaging cycle; falling edges are not used because they do not reliably mark cycle ends. For trial-based sessions, the cycle stream is divided at inter-cycle gaps greater than five times the median cycle period. The number of cycles assigned to each trial is checked against the cycle count read from the SLAP2 `.dat` file, with a scan-line-based estimate used when that count is unavailable. Continuous sessions, and trial-based sessions for which gap detection does not yield the expected number of trials, use sequential cycle assignment based on the recorded cycle counts or scan-line totals. An extra leading HARP cycle group is removed only when the processed experiment summary, HARP gaps, and available `.dat` trial numbers jointly identify it as unmatched acquisition data.

Within each trial, an effective lines-per-cycle value is calculated from the maximum recorded scan-line index and the number of detected HARP cycles. Samples are assigned to cycles from their scan-line indices and linearly interpolated between consecutive cycle-start timestamps; the final cycle end is estimated from the mean measured cycle period. If the sample-derived and HARP-derived cycle counts disagree, timestamps are interpolated across the complete trial as a fallback. Because both DMDs share the same physical scanner but only DMD1 supplies the HARP cycle clock, the DMD1 alignment also produces scan-line-to-time control points at each cycle boundary. DMD2 sample times are obtained by interpolating its independently recorded scan-line indices against those control points. The pipeline verifies expected sample counts and strictly increasing timestamps and writes diagnostic plots of cycle periods, trial assignments, line-index corrections, and residual timing behavior.

#### Mesoscope 2-Photon Imaging NWB Packaging Pipeline

All processed data were packaged into Neurodata Without Borders (NWB) format [@rubel2022nwb]. NWB packaging was performed as an integrated step of the 2-Photon processing pipeline (mentioned above) which produced NWBs in the Zarr format containing the processed 2-Photon data.

A secondary pipeline, also run in nextflow DSL2 on the CodeOcean platform ([https://codeocean.allenneuraldynamics.org/capsule/8980147/tree](https://codeocean.allenneuraldynamics.org/capsule/8980147/tree)) consolidated all processing outputs together with raw synchronization data and behavioral data into a single NWB file per session. This included several steps run in parallel, whose outputs were merged into the final combined NWB:

- Converting the Pophys processing pipeline’s Zarr NWB to an h5py NWB using a capsule NWB-Zarr-HDMF-Conversion ([https://github.com/AllenNeuralDynamics/NWB-Zarr-HDMF-Conversion](https://github.com/AllenNeuralDynamics/NWB-Zarr-HDMF-Conversion))

- Generating a synchronized stimulus table that is time-aligned to the recorded ophys timing. Described above under “Synchronized Stimulus Table Generation - Mesoscope” This is then split into several intervals tables based on the type of stimulus shown and packaged into a copy of the ophys NWB.

- Processing the behavior videos of the eye into eye tracked output. Described above in “Eye Tracking”

- Aligning the eye tracking output to the recorded synchronized timing and packaging it into a copy of the ophys NWB, using a capsule aind-eye-tracking-nwb ([https://github.com/AllenNeuralDynamics/aind-eye-tracking-nwb](https://github.com/AllenNeuralDynamics/aind-eye-tracking-nwb))

- Aligning the running speed traces to the recorded synchronized timing and packaging it into a copy of the ophys NWB, using a capsule aind-running-speed-nwb ([https://github.com/AllenNeuralDynamics/aind-running-speed-nwb](https://github.com/AllenNeuralDynamics/aind-running-speed-nwb))

- Generating a new data description.json that references the input data, and includes the name of the newly generated data. Aggregating processing.json output from the eye tracking processing and the stim table generation into a new processing.json. Copying the remaining inputted metadata jsons (including procedures.json, quality_control.json, rig.json, session.json, subject.json)

- Finally, merging the resulting NWBs; the stimulus table NWB, the running speed NWB, and the eye tracking NWB, into one complete NWB using aind-nwb-utils ([https://github.com/AllenNeuralDynamics/aind-nwb-utils](https://github.com/AllenNeuralDynamics/aind-nwb-utils))

- The NWBs were then uploaded to their dandiset using the DANDI command line interface ([https://github.com/dandi/dandi-cli](https://github.com/dandi/dandi-cli))

Completed mesoscope NWB files were deposited in [DANDI:001768](https://dandiarchive.org/dandiset/001768).

#### Neuropixels Ephys NWB Packaging Pipeline

The processed data were also packaged into an NWB file during their respective processing pipeline mentioned above. This pipeline included two capsules which were run in sequence, appending processed ecephys information to a base subject NWB. They were aind-ecephys-nwb ([https://github.com/AllenNeuralDynamics/aind-ecephys-nwb](https://github.com/AllenNeuralDynamics/aind-ecephys-nwb)), which packaged LFP, electrode information, and device metadata, followed by aind-units-nwb ([https://github.com/AllenNeuralDynamics/aind-units-nwb](https://github.com/AllenNeuralDynamics/aind-units-nwb)) which packaged the units table of the units outputted from kilosort and their associated processed and postprocessed metric into the NWB.

A secondary pipeline, also run on the CodeOcean platform, took the output spike sorted NWB and the raw synchronization and behavior data to produce a complete NWB. This was done by appending data to the NWB in a sequence of processing capsules. This included;

- Converting the Spike sorting processing pipeline’s Zarr NWB to an h5py NWB using a capsule NWB-Zarr-HDMF-Conversion ([https://github.com/AllenNeuralDynamics/NWB-Zarr-HDMF-Conversion](https://github.com/AllenNeuralDynamics/NWB-Zarr-HDMF-Conversion))

- Using a synchronized stimulus table that is time-aligned to the recorded ecephys timing, this was generated prior to CodeOcean upload performed on Allen Institute rig computers. This process is described above under “Synchronized Stimulus Table Generation - Ephys” This table is then split into several intervals tables based on the type of stimulus shown and packaged into the NWB

- Processing the behavior videos of the eye into eye tracked output. Described above in “Eye Tracking”.

- Aligning the eye tracking output to the recorded synchronized timing and packaging it into the NWB, using a capsule called aind-eye-tracking-nwb ([https://github.com/AllenNeuralDynamics/aind-eye-tracking-nwb](https://github.com/AllenNeuralDynamics/aind-eye-tracking-nwb))

- Aligning the running speed traces to the recorded synchronized timing and packaging it into the NWB, using a capsule called aind-running-speed-nwb ([https://github.com/AllenNeuralDynamics/aind-running-speed-nwb](https://github.com/AllenNeuralDynamics/aind-running-speed-nwb))

- The NWBs were then uploaded to their dandiset using the DANDI command line interface ([https://github.com/dandi/dandi-cli](https://github.com/dandi/dandi-cli))

Completed Neuropixels NWB files were deposited in [DANDI:001637](https://dandiarchive.org/dandiset/001637).

#### SLAP2 NWB Packaging Pipeline

SLAP2 data were packaged by a [Code Ocean pipeline](https://codeocean.allenneuraldynamics.org/pipelines/f8d26d18-3daf-45fd-9671-32b68d2a9441) whose principal synchronization and NWB assembly step is the [SLAP2 NWB packaging capsule](https://codeocean.allenneuraldynamics.org/capsule/11f8d942-a12c-44b5-84db-d084164294d1/tree). The capsule combines the raw SLAP2 session, the processed experiment-summary output from the motion-correction and source-extraction workflow, HARP data, stimulus tables, and the eye-tracking output described above. It can create a metadata-populated base NWB with `aind-nwb-utils` or append to a supplied NWB in HDF5 or Zarr form. The resulting file contains the synchronized neural, stimulus, locomotion, and eye-tracking data for one session.

The packaging procedure includes the following steps:

- Reading `instrument.json` and `acquisition.json` to register the SLAP2 microscope, optical channels, excitation and emission wavelengths, indicators, targeted structures, acquisition rates, and one NWB `ImagingPlane` for each DMD imaging path.

- Applying the SLAP2-HARP alignment described above to the processed fluorescence arrays from both DMDs. Candidate raw acquisitions are reconciled with the processed trial count across both planes so that the same acquisition and any excluded leading trials are used consistently.

- Creating an `ImageSegmentation` interface with one `PlaneSegmentation` per DMD. Three-dimensional source profiles are maximum-projected along z and stored as weighted NWB pixel masks, with additional columns retaining the minimum and maximum active z indices for each source.

- Packaging the synchronized baseline fluorescence (`F0`) and calculated dF/F traces for each available green or red channel as `RoiResponseSeries` objects linked to the corresponding ROI table. Registered, motion-corrected mean images for each channel and the source-extraction activity image are stored as `ImageSeries` objects in the `ophys` processing module.

- Converting the synchronized stimulus records into separate `TimeIntervals` tables by block type. HARP wheel-encoder samples are retained as raw signed counter values and are also unwrapped and converted to wheel rotation and linear running speed in the `running` processing module. The common eye-tracking procedure described above is joined to authoritative per-frame HARP camera timestamps by video frame number and added to the same NWB file.

- Generating synchronization, running, eye-tracking, receptive-field, and stimulus-tuning quality-control outputs. The capsule also writes structured processing provenance that records the stimulus-table conversion, SLAP2-HARP synchronization, and ophys NWB packaging steps and their dependencies.

Completed SLAP2 NWB files were deposited in [DANDI:001424](https://dandiarchive.org/dandiset/001424) alongside the Neuropixels and mesoscope releases.

::::

# Data records

The release comprises modality-specific recording-sessions. Datasets are available both through AWS S3 public buckets, Code Ocean public collections as well as NWB files on DANDI (see Methods). Together those resources contain both raw and derived neural, stimulus, and behavioral data. AWS S3 public assets provide direct access to raw and derived data. Code Ocean collections also contain reproducible processing code used to generate derives assets. NWB files on DANDI should be used as a permanent record from which scientific analysis are derived.

This data release manuscript is intended to provide a documented foundation for future analysis of this rich, multi-modal dataset. Below, we first introduce the total number of sessions recorded and their respective training context. Then, we introduce through the NWB files and the available raw data and the processed assets within them. Using, those assets, we share analysis, for each recording modality, of data quality along with code replicating those. We end with analyses of Neuropixels mismatch responses across predictive contexts and behavioral variability across modalities. Most static figures have a dynamic counter-part that can be accessed through the linked manuscript repository. Those dynamic figures provide a complementary educational resource to help build an intuition on the features and properties of this dataset.

## Data tables

[Figure 2](#fig-recording-session-inventory) summarizes animal and session coverage for Neuropixels, mesoscope, and SLAP2. The [committed acquisition worksheet](./figure_sources/data/experimental-sessions.csv), retrieved on 2026-08-28 ([provenance](./figure_sources/data/experimental-sessions.provenance.json)), contains 198 acquisition records: 64 Neuropixels acquisition records from 16 mice, 91 mesoscope acquisition records from 10 mice, and 43 SLAP2 acquisition records from 13 mice. This inventory retains failed, repeated, and aborted entries to document the data acquisition process.

Excluding empty session IDs and entries marked `aborted` yields 61 unique Neuropixels session IDs, 91 unique mesoscope session IDs, and 40 unique SLAP2 session IDs. The interactive Sessions table further selects records with worksheet QC status `Pass` (case-insensitive), yielding 58 Neuropixels sessions from 16 mice, 83 mesoscope sessions from 10 mice, and 34 SLAP2 sessions from 11 mice. The QC-passing SLAP2 set contains 24 glutamate sessions, 9 voltage sessions, and 1 session with an unclassified green recording channel; 12 of these 34 sessions are classified as pilot/other rather than one of the four predictive contexts. These counts describe the committed worksheet snapshot and its session-level QC selection, not the number of archived NWB files or the unit- and analysis-specific inclusion sets reported below.

:::{iframe} ./interactive/data-explorer.html
:label: fig-recording-session-inventory
:width: 100%
:title: Recording-session inventory and quality control across modalities
:placeholder: ./images/figures/generated/session-inventory.svg

Recording-session inventory and quality-control summary across modalities.
Complete worksheet inputs are shown for **A,** Neuropixels;
**B,** mesoscope; and **C,** SLAP2. SLAP2
sessions are separated into **SLAP2 Glutamate** and **SLAP2 Voltage** modalities
from the public worksheet's intended green recording channel: GluSnFR values are
classified as glutamate and ASAP values as voltage; blank channel values remain
unclassified as SLAP2. Panel C separates Glutamate and Voltage
sessions into vertically stacked subgroups, each containing only mice with the
corresponding intended green recording channel.
Failed sessions are unfilled with borders colored by session
type; numbered markers identify descriptive QC tags listed in the legend. Across panels,
indigo, teal, brown, and gold
denote sensorimotor, standard oddball, sequence, and duration sessions,
respectively. Mice are ordered by cohort; where both are present, whitespace
separates the motor-first and sequence-first groups defined in [Figure 1C](#fig-graphical-abstract).
Failed, repeated, and aborted acquisition attempts are retained.
:::
## NWB file contents

All datasets from this project are packaged as Neurodata Without Borders (NWB) files [@rubel2022nwb] and deposited on the DANDI Archive. Each modality is associated with a single DANDI set. Neuropixels electrophysiology sessions are available at [DANDI:001637](https://dandiarchive.org/dandiset/001637), mesoscope two-photon imaging sessions at [DANDI:001768](https://dandiarchive.org/dandiset/001768), and SLAP2 dendritic-imaging sessions at [DANDI:001424](https://dandiarchive.org/dandiset/001424). NWB files can be streamed directly from DANDI without downloading the complete asset; see [Accessing the data and code](#data-access) below. The [OpenScope Databook](https://alleninstitute.github.io/openscope_databook) provides companion analysis notebooks for selecting sessions and working with the electrophysiology, imaging, and behavioral objects introduced here. The **Interactive** view presents the native collapsible PyNWB structure of one pinned public file per modality. The **Static** view maps scientific questions
to corresponding NWB objects and PyNWB entry points. Object names can differ
slightly among sessions; the paths shown here reflect representative files in
these Dandisets.

:::{iframe} ./interactive/nwb-file-contents.html
:label: nwb-file-contents-viewer
:width: 100%
:title: Interactive NWB structures and static question tables
:::

<!-- Retained temporarily as the source reference for the upcoming table redesign.
:::::::{dropdown} Interactive
:open:

Open a field to inspect nested containers, tables, dataset shapes, and
representative PyNWB access paths.

:::::{dropdown} Neuropixels
:open:
:::{include} ./figure_sources/data/nwb-file-contents/neuropixels.html
:::
:::::
:::::{dropdown} Mesoscope
:::{include} ./figure_sources/data/nwb-file-contents/mesoscope.html
:::
:::::
:::::{dropdown} SLAP2
:::{include} ./figure_sources/data/nwb-file-contents/slap2.html
:::
:::::
:::::::
:::::::{dropdown} Static

:::::{dropdown} Shared
:open:

**Shared across modalities:** session context, behavior, and stimulus timing
use the same acquisition clock, making these objects the starting point for
aligned analyses.

| Question | NWB contents | Representative PyNWB entry point |
| --- | --- | --- |
| When and from which animal was the session recorded? | Root session metadata and `/general/subject` contain the session ID and datetime, institution, subject ID, species, age, sex, and genotype. | `nwbfile.session_id`, `nwbfile.session_start_time`, `nwbfile.subject` |
| What stimulus was shown at each time? | `/intervals/*_presentations` contains one `TimeIntervals` table per block. Rows include `start_time`, `stop_time`, and stimulus parameters such as orientation, spatial and temporal frequency, contrast, position, phase, and trial type. | `nwbfile.intervals[table_name].to_dataframe()` |
| When was no stimulus presented? | `/intervals/spontaneous_presentations` marks gaps between stimulus blocks. | `nwbfile.intervals["spontaneous_presentations"]` |
| Was the animal moving? | `/processing/running` contains synchronized wheel rotation and computed running speed. | `nwbfile.processing["running"]["running_speed"]` |
| Was the animal looking at the display? | When available, `/processing/eye_tracking` contains pupil, corneal-reflection, and eye ellipse fits plus likely-blink intervals. | `nwbfile.processing["eye_tracking"]` |

:::::
:::::{dropdown} Neuropixels

**Neuropixels NWB files ([DANDI:001637](https://dandiarchive.org/dandiset/001637)):**
connect spike-sorted units to their probes, anatomical positions, quality
metrics, and local field potentials.

| Question | NWB contents | Representative PyNWB entry point |
| --- | --- | --- |
| Which units were isolated, and do they pass quality control? | `/units` contains firing rate, ISI violations, presence ratio, amplitude cutoff, SNR, d-prime, isolation distance, silhouette score, sliding refractory-period violations, and a default QC flag. | `nwbfile.units.to_dataframe()` |
| When did a unit spike, and what was its waveform? | Ragged `spike_times` plus mean and standard-deviation waveforms are columns of `/units`. | `nwbfile.units["spike_times"][unit_row]` |
| Where was each unit recorded? | Unit rows identify the probe and electrode and include estimated 3D coordinates. `nwbfile.electrodes` describes every channel, probe group, and shank-relative position. | `nwbfile.electrodes.to_dataframe()` |
| Which probes were used? | `/general/devices` registers up to six Neuropixels probes and their serial numbers. | `nwbfile.devices` |
| What was the local population signal? | `/processing/ecephys/LFP` contains downsampled local field potential per probe (96 channels at approximately 2,500 Hz). | `nwbfile.processing["ecephys"]["LFP"]` |

:::::
:::::{dropdown} Mesoscope

**Mesoscope NWB files ([DANDI:001768](https://dandiarchive.org/dandiset/001768)):**
organize optical physiology by imaging plane so ROIs, traces, events, and
summary images remain connected.

| Question | NWB contents | Representative PyNWB entry point |
| --- | --- | --- |
| Where and how was each plane imaged? | `nwbfile.imaging_planes` describes eight simultaneous VISp and VISl planes, including excitation wavelength, imaging rate, grid spacing, indicator, cortical location, and field-of-view origin. The mesoscope is registered in `nwbfile.devices`. | `nwbfile.imaging_planes`, `nwbfile.devices` |
| Which pixels belong to each ROI? | `/processing/<plane>/image_segmentation` contains 512 × 512 px ROI masks with dendrite probability scores. | `nwbfile.processing[plane]["image_segmentation"]` |
| How does fluorescence change over time? | Each plane contains raw, neuropil, neuropil-corrected, and ΔF/F time series. | `nwbfile.processing[plane]["dff_timeseries"]` |
| Where are inferred neural events? | Each plane's `event_timeseries` stores deconvolved event traces. | `nwbfile.processing[plane]["event_timeseries"]` |
| What does the field of view look like? | Each plane's `images` interface contains average projection, maximum projection, and segmentation-mask summary images. | `nwbfile.processing[plane]["images"]` |

:::::
:::::{dropdown} SLAP2

**SLAP2 NWB files ([DANDI:001424](https://dandiarchive.org/dandiset/001424)):**
connect source masks, mean and activity images, and fluorescence traces within
each DMD imaging path.

| Question | NWB contents | Representative PyNWB entry point |
| --- | --- | --- |
| Where and how was each DMD path imaged? | `nwbfile.imaging_planes` describes the DMD1 and DMD2 imaging planes, optical channels, indicator, and field geometry. The SLAP2 microscope is registered in `nwbfile.devices`. | `nwbfile.imaging_planes`, `nwbfile.devices` |
| Which pixels belong to each extracted source? | `/processing/ophys/ImageSegmentation/PlaneSegmentation_DMD*` stores one weighted `pixel_mask` per source. | `nwbfile.processing["ophys"]["ImageSegmentation"]` |
| What source and structural images are available? | `/processing/ophys/DMD*_mean_image_channel*` stores mean channel images, and `DMD*_activity_image` stores the source-localization activity projection. | `nwbfile.processing["ophys"]["DMD1_activity_image"]` |
| How does each source change over time? | `/processing/ophys/Fluorescence_DMD*/DMD*_dFF` stores source ΔF/F with timestamps; the corresponding `DMD*_F0` series stores baseline fluorescence. | `nwbfile.processing["ophys"]["Fluorescence_DMD1"]["DMD1_dFF"]` |

:::::
:::::::
-->

## Raw data across recording modalities

The modalities produce different native data structures: multichannel extracellular-voltage time series for Neuropixels, fluorescence image frames for mesoscope, and sparse dendritic detector samples for SLAP2. [Figure 3](#fig-aligned-neural-signals) presents source-backed excerpts from one public session per modality, showing the recording geometry and native signals that underlie the unit and source extraction described next. Optical contrast is scaled independently for *display*, so brightness should not be interpreted as a quantitative comparison across modalities.

:::{iframe} ./interactive/neural-viewer.html
:label: fig-aligned-neural-signals
:width: 100%
:title: Raw recordings and extracted neural signals
:placeholder: ./images/figures/generated/raw-neural-recordings.svg

**Brain targeting, neural recordings, and extracted activity across modalities.**
Representative data from one recording session per modality.

**(A-C)** Targeting strategies. Neuropixels uses six acute trajectories across
cortical and subcortical structures (A); mesoscope samples eight planes across
VISp and VISlm (B); SLAP2 samples proximal and apical dendritic compartments
of a layer II/III pyramidal neuron (C). Dotted connectors link sampling scales,
not simultaneous recordings. Matching labels and outlines link probes/planes
to D-F.

**(D)** Raw voltage heatmaps from six Neuropixels probes, with sampled brain
regions indicated. **(E)** Raw mesoscope images from eight planes in primary
(VISp) and lateral (VISl) visual cortex. **(F)** SLAP2 reference-stack maximum
projections from two imaging depths (DMD1, top; DMD2, bottom). Cyan marks the
six targeted raster regions in each field.

**(G-I)** Extracted units or sources from Neuropixels probe A (G), the VISp
layer 2/3 plane at 152 µm depth (H), and SLAP2 DMD1 (I). Sorted spikes are
overlaid on common-mode-corrected voltage (G); segmentation masks are shown
over registered reference images (H, I). The dashed outline in I marks the
annotated somatic region.

**(J-L)** Activity traces from ten activity-bearing units or sources per modality. Neuropixels and SLAP2
are sampled evenly across extraction order. Mesoscope examples favor positive-transient
contrast over first-difference noise; samples are unaltered. Colors correspond to G-I.
Traces show firing rates over 12 s (J; spikes/s) or fluorescence changes over
30 s (K, L; $\Delta F/F$, %). Traces are vertically offset, with shared amplitude
scales within each modality. Source counts are not equivalent neuron counts
across modalities.
:::

(fig-segmentation-viewers)=
## Units extraction

Unit extraction identifies the spatial sources and activity traces used for
subsequent analyses, but these sources represent different biological signals
across modalities. For Neuropixels, Kilosort 4 groups extracellular spike
waveforms into clusters, yielding spike times, mean waveforms, and quality
metrics. Sorter labels and quality metrics distinguish putative single-unit
activity from multi-unit activity; a sorted cluster should not automatically be
treated as an isolated neuron. For mesoscope, Suite2p identifies cell-sized
regions of interest (ROIs) in motion-corrected imaging planes. Each ROI is
associated with neuropil-corrected fluorescence and $\Delta F/F$ traces, from
which OASIS deconvolution estimates spike-related events rather than directly
measuring action potentials.

For SLAP2 glutamate imaging, SILo localizes spatially sparse glutamate-release sources along dendrites, refines their spatial profiles, and extracts their fluorescence time courses. Multiple extracted sources can belong to the same neuron, so source counts are not neuron counts. [Figure 3](#fig-aligned-neural-signals) compares the spatial filters and matched activity traces from representative sessions. The preprocessing, segmentation, source-extraction, and curation procedures are described under [Data processing](#data-processing) in Methods.

[Figure 4](#fig-mesoscope-unit-extraction) reports mesoscope event-amplitude signal quality; [Figure 5](#fig-unit-extraction-plan) presents the separate SLAP2 glutamate analysis. Their source counts and quality measures retain their modality-specific definitions: three event-amplitude classes for mesoscope ROIs, and median event amplitude for SLAP2 glutamate sources.

:::{iframe} ./interactive/mesoscope-plane-snr.html
:label: fig-mesoscope-unit-extraction
:width: 100%
:title: Unit extraction and event-amplitude signal quality for mesoscope two-photon imaging.
:placeholder: ./images/figures/generated/figure-06-unit-extraction-mesoscope.svg

**Mesoscope event-amplitude signal quality.** Panels progress left to right
and top to bottom; the separate SLAP2 analysis is in
[Figure 5](#fig-unit-extraction-plan).
**A,** Example ROI 84 from VISp_1 at 296 µm in
`multiplane-ophys_839909_2026-02-26`: a 60 s `dF/F` excerpt starting one
quarter of the way into the recording, with its individual footprint on the
average projection at right (**B,** orange outline). Orange triangles mark
onsets of positive runs in the saved, quantized OASIS series, not new detections;
one onset is labeled directly. They are indicative excerpt marks, not the
pipeline's full-recording event count (3,954 events for this ROI).
This display example was selected by visual review for a sparser excerpt and
a clearer, more isolated somatic profile; it is not a cohort activity estimate.
The zero-centered gray band is plus/minus three saved non-event baseline-noise
SD, a noise reference rather than a detection threshold. OASIS event amplitudes
are not raw calcium-transient peak amplitudes; no raw-peak measurement arrow
is substituted for them.
**C–E,** Three representative ROIs from this same FOV show their full-recording
event-amplitude fractions: High SNR ROI 103 (C; 2,314 events), Intermediate
ROI 81 (D; 1,992 events), and Low SNR ROI 272 (E; 3,952 events).
Examples are selected nearest their class's cohort-wide centroid among ROIs
in the displayed FOV. These are event fractions, not amplitude histograms.
Only the below-2 and above-4 SD fractions used by the scatter axes are
displayed, each divided by all events, without renormalizing after omitting
the middle-range bar. The displayed percentages therefore need not sum to 100.
Each detected event is
assigned an amplitude in standard deviations of that ROI's own non-event
`dF/F` noise, and each ROI is summarised by the fraction of its events falling
below 2 SD, between 2 and 4 SD, and above 4 SD. Three ROIs illustrate the
resulting classes. **F,** One average-projection FOV, VISp_1 at 296 µm,
with all 277 somatic ROIs transparently filled by archived class:
181 Low SNR (gold), 85 Intermediate (blue), and 11 High SNR (green).
White, dark-edged rings and ROI IDs identify the three fraction examples,
not the trace ROI. This is one plane from one session, not a spatial pool.
**G,** The scatter places all 175,508 cohort ROIs in that feature space;
the same three rings and ROI IDs identify the examples. Only the dense point
cloud is rasterized at fixed display resolution; axes and text remain editable.
Classes come from a k-means fit (k = 3) on the three
standardised fractions, ordered by the centroid's > 4 SD fraction. The fit is
performed **once over the whole cohort** rather than within each session;
86% of ROIs keep the label a within-session fit would have given them, and
the per-session label is retained in the released table as
`amp_threshold_quality_class_session`. Fitting within each session compresses
the across-session variation shown in **I**, narrowing the per-session High
SNR share from 6.3–41.2% to a much tighter band. **H,** Class composition
across both cortical areas, four depth bins, and ten mice is shown on one
shared vertical 0–100% stacked-bar axis. Each bar uses the original
ROI-weighted denominator for its group; the area, depth, and mouse summaries
reuse the same cohort and are not disjoint samples. Class composition is
nearly identical between the two imaged areas (22% High SNR in VISp against
21% in VISl) but depends strongly on imaging depth: the High SNR share falls
from 38% at 151–250 µm to 16% at 251–350 µm and 2.6% below 350 µm
(38,517 ROIs); the shallowest bin (25,295 ROIs at ≤ 150 µm) sits at 25%,
below the 151–250 µm peak. Pooling each animal's sessions gives a High SNR
share between 8% and 34% across the ten mice.
**I,** Black dots show all 81 sessions individually, grouped by the labeled
mouse IDs, so within-animal spread remains visible; each black segment is
that mouse's median session-level High SNR fraction.
Depths are reported in µm rather than named cortical layers because these
planes are not registered to a layer atlas. The counting unit is the somatic
ROI, which is not equivalent to the glutamate-release sources in the SLAP2
figure. The cohort is 81 of the 83 QC-Pass mesoscope sessions of the 91
released, covering all 10 mice and 175,508 ROIs (51,694 Low SNR, 85,860
Intermediate, 37,954 High SNR); the two QC-Pass sessions omitted lack a
resolvable processed-asset path. The interactive comparison contains 1,810
ROIs across eight planes from a different example session,
`multiplane-ophys_839909_2026-02-20_12-53-27`, with three candidate
signal-to-noise definitions and 60 s trace excerpts. It does not contain the
complete 81-session cohort.
:::

:::{figure} ./images/figures/generated/figure-05-unit-extraction-plan.svg
:label: fig-unit-extraction-plan
:alt: One SLAP2 raw glutamate trace with detected events, an amplitude arrow and a noise-reference band, beside its source footprint; two dendritic maps with sources colored by median event amplitude; a cumulative distribution of median event amplitude with one gray line per session and a black line for all sources; source distributions for the two imaging paths and for each session.
:width: 100%

**SLAP2 glutamate signal quality.** **A,** DMD1 source 9 from
`sub-794237_ses-20250508T145040`: its raw ΔF/F trace over the 900-920 s interval,
with its individual footprint on the native mean image at right (**B**). Orange
triangles mark detections from an exponential matched filter with a 20 ms decay
constant and a 3 SD detection level, applied to a nominal 200 Hz sample series.
The gray band is the full-recording raw median plus/minus three raw-noise SD: a
noise reference, **not** the detection threshold, which applies to the filtered
trace and its own noise scale. The single black arrow spans the largest measurable
event amplitude in the displayed window, from its preceding local baseline (the
median 20-60 ms before detection) to its raw peak (the maximum within 40 ms after
the detection). Event amplitudes divide that difference by the raw-trace noise SD.
**C, D,** The DMD1 (proximal dendrites) and DMD2 (apical dendrites) maps of the same
session, with each source filled by its median event amplitude on the shared color
scale (2nd-98th percentile of all sources; arrowheads mark values beyond it). The
white ring marks the source in A. The maps show this session only.
**E,** Cumulative distribution of median event amplitude: one gray line per session
and a black line for all 2,521 sources with a measurable noise floor (median 4.43 SD;
interquartile range 3.98-5.07 SD). The dashed line marks 2.5 SD, the median
amplitude of detections on noise-only surrogates: for each glutamate-only source,
detection windows were removed, the Fourier phases of the remaining trace were
randomized, and the same detector was run.
**F,** Sources by imaging path, DMD1 (1,246 sources) and DMD2 (1,275 sources). Dots
are sources, colored as in C and D; black bars mark the median and interquartile
range. The proximal and apical labels follow the NWB imaging-plane metadata, which
records them for mouse 794237. **G,** The same per session, ordered by cohort,
mouse and acquisition date, with brackets grouping sessions by mouse. In F and G the
axis ends at 8 SD; 30 sources with larger values (maximum 391 SD) are drawn at the
top edge. The pools in F and the sessions in G reuse the same sources.
The archive contains 2,540 sources from 20 sessions and 8 mice; 19 sources with an
undefined noise floor are excluded. Sources are not neuron counts. Twelve sessions
are glutamate-only; the other eight also image calcium and contain only
non-negative, denoised ΔF/F, so their noise SD is a denoiser residual. Their higher
amplitudes (median 5.27 against 4.15 SD) therefore reflect processing, not
preparation quality, and the noise-only reference uses the glutamate-only sessions
only. Source data are from
[DANDI:001424](https://dandiarchive.org/dandiset/001424/draft/files).
:::

### Neuropixels recordings

(fig-supp-neuropixels-unit-yield)=
To support repeated targeting while avoiding blood vessels, each probe's entry point was shifted slightly from its position on the previous day. Across 59 sessions from 16 mice, mean QC-passing unit yield per recorded probe declined from 100% of the day-1 baseline to 71.2% on day 4 ([Figure 6D](#fig-ecephys-qc-dashboard)). Unit-quality metrics and unit-location drift summaries are shown alongside this yield summary in [Figure 6](#fig-ecephys-qc-dashboard).

:::{iframe} ./interactive/openscope_qc_dashboard.html
:label: fig-ecephys-qc-dashboard
:width: 100%
:title: Neuropixels Unit Quality Control and Stability
:placeholder: ./images/figures/generated/openscope_qc_dashboard_static.svg

Neuropixels unit quality control and signal stability across recording days.
**A,** A 200 ms raw AP-voltage excerpt from the peak electrode of sorted unit 201
(mouse 830846, session `ecephys_830846_2026-03-09_10-32-54`, Probe A, AP192,
ACAv5). All 6,000 native 30 kHz samples are shown without filtering, smoothing,
or interpolation, using the recorded ADC-to-µV conversion; the excerpt begins
at 88.673061 s on the synchronized acquisition clock and contains ten assigned
spikes. This deliberately spike-rich example is the first post-60-s window
with six assigned spikes spanning less than 180 ms, starting 10 ms before
the first spike; it is not a representative firing-rate estimate. Blue triangles mark
spikes assigned to this unit in the NWB file. Electrode voltage also contains
background and contributions from other units; it is not an isolated unit's
membrane potential. Below, recorded voltage zooms contrast a 2.77 ms ISI from
unit 201 with a genuine 0.67 ms ISI from unit 60 (Probe A, AP83; acquisition
time 1443.734306 s), respectively above and below the saved pipeline's 1.5 ms
threshold. The latter cluster passes SNR, presence-ratio and amplitude-cutoff
gates but fails the ISI-ratio gate (ratio 0.0247);
a refractory violation is evidence of possible contamination, not proof of
a specific sorting error. The SNR explanation shows one recorded event in a
20 ms AP192 excerpt centered on the second assigned spike of the top trace,
cropped from the committed 500 ms recording with all 600 native samples
retained. It replays the saved analyzer's phase shift, 300 Hz high-pass filter,
channel selection and global median reference. The arrow illustrates
zero-baseline-to-trough amplitude on this individual event; the released SNR
instead uses the mean waveform's baseline-to-negative-trough height
(199.84 µV), divided by the saved same-channel background noise level
(14.92 µV), giving SNR 13.40. The light-gray shaded band is plus/minus
one saved same-channel noise level, not the full noise excursion range or
an estimate fitted to this 20 ms excerpt. Noise was estimated as the mean of MAD-based noise
levels from twenty random 500 ms chunks (10 s total), not just the displayed
excerpt; the original random chunk positions were not saved. These
preprocessing-matched quantities must not be confused with noise estimated
from the unfiltered raw-voltage excerpt.
All examples are measured, not schematic. Amplitude cutoff and presence ratio
remain inclusion criteria, but are not illustrated in A.
The [voltage snapshot](./figure_sources/data/ecephys-unit-trace.json) and
[extraction provenance](./figure_sources/data/ecephys-unit-trace.provenance.json)
identify the source units, electrodes, raw AP chunks, sample intervals, sorting
run, analyzer version, and measurement parameters.
The electrode is the channel with the largest negative trough in the unit's
recorded mean waveform, matched to the raw AP store by channel name.
Population analyses (B, C, D, F, G) include 192,273 units from 59 sessions
across 16 mice; the excluded 60th session (mouse 832691 on 2026-03-25) failed
inventory QC because of mouse stress, while session `830851_2026-03-17` is retained.
Displayed distributions retain units passing ISI-violations
ratio <0.01, presence ratio >0.90, amplitude cutoff <0.10, SNR >=3.0, and
localized cortical depth, excluding unlabeled ('void') channels.
**B,** Empirical cumulative distribution functions (ECDFs) of unit SNR,
comparing initial (first session, blue) and final (last session, orange)
recordings. Bold lines denote pooled populations; faint lines show individual
mice. **C,** ECDF of refractory-period ISI-violation ratios.
**D,** Recording-day unit yield across the same 59 sessions from 16 mice,
using the same QC gates as B, C, F, and G.
Light-gray lines connect each mouse's sessions, the bold black line shows the daily mean,
and *n* is the number of sessions on each day. Retained QC-passing units are divided by the
recorded probe count and normalized to each mouse's day-1 value. Mean yield
declines from 100% on day 1 to 71.2% on day 4.
**E,** Measured unit-location drift for unit 201, reconstructing its saved
`drift_ptp` (31.09 µm): median vertical spike location in each complete 60 s
bin with at least 100 spikes, plotted relative to the unit's full-session
median location. Black solid segments join adjacent valid bins; bins with
fewer spikes remain gaps rather than being interpolated, and the partial trailing
minute is excluded; the arrow spans the maximum minus minimum valid-bin
median. Spike locations use the saved SpikeInterface 0.103.0 grid-convolution
method. Sorting used Kilosort 4 with motion correction enabled, but this
postprocessing per-unit location metric is not Kilosort's global
motion-correction estimate.
**F,** ECDF of peak-to-peak unit-location drift (µm), with populations and
line encodings as in B.
**G,** Unit SNR by depth from cortical entry across mice
(50 µm depth bins; 0 = brain surface), rendered as unsmoothed vector cells.
Panels B, C, and D share a row, with E, F, and G below in left-to-right order.
Measured panels regenerate offline from
the committed snapshot and provenance derived from
[Dandiset 001637](https://dandiarchive.org/dandiset/001637/draft/files).
:::

### Mesoscope two photon imaging

Event extraction quality is reported in [Figure 4](#fig-mesoscope-unit-extraction) over 81 of the 83 QC-Pass mesoscope sessions of the 91 released, covering all 10 mice and 175,508 segmented ROIs. Events are the processing pipeline's own OASIS series rather than a re-detection, and each event is measured as an amplitude in standard deviations of its ROI's non-event `dF/F` noise. Summarising every ROI by the fraction of its events below 2 SD, between 2 and 4 SD, and above 4 SD separates ROIs whose detected activity is unambiguous against their own noise floor from those whose is not, and a three-way k-means fit over the whole cohort turns that description into Low SNR, Intermediate and High SNR classes.

Quality is governed far more by imaging depth than by imaged area. The two areas are nearly indistinguishable (22% High SNR in VISp against 21% in VISl), whereas the High SNR share falls from 38% at 151–250 µm to 16% at 251–350 µm and 2.6% below 350 µm. The deepest plane of each area therefore contributes many more ROIs whose events sit close to their noise floor, which is a consideration when pooling ROIs across planes in downstream analyses. Per-session composition varies appreciably within as well as between animals (6.3–41.2% High SNR across sessions), so  session identity is worth retaining as a grouping factor.

Two further quality questions remain in preparation: motion correction across planes within and across sessions, and baseline and calcium-kernel stability in the `dF/F` series. The signal-to-noise definition used here was selected by comparing three candidates on a single session; that comparison, and a rotatable depth view of ROI positions, are available in the interactive view of [Figure 4](#fig-mesoscope-unit-extraction).

Because each mouse was imaged repeatedly in the same fields of view, ROIs can be followed across sessions. For each imaging plane, the average projection of every session was rigidly aligned (rotation and translation) to a reference session, and ROI footprints were matched one-to-one across sessions with a calibrated match probability; matched tracks were then reviewed manually before any cross-session analysis ([Figure 7](#fig-mesoscope-registration)). Alignment quality, measured as the masked normalized cross-correlation between each aligned session and its plane reference, exceeded 0.8 on average in every plane of both areas, far above the same images before alignment and above the value obtained when a session is aligned to the wrong plane ([Figure 7C](#fig-mesoscope-registration)). Registration diagnostics support but do not by themselves establish the identity of every matched ROI, so the reviewed match tables should be treated as a starting point for cross-session analyses rather than ground truth.

:::{figure} ./images/figures/generated/mesoscope-registration.svg
:label: fig-mesoscope-registration
:alt: Reference-day mesoscope images with accepted cell outlines for eight imaging planes, close-ups of tracked cells across eight sessions, and alignment quality against imaging depth for ten mice.
:width: 100%

**Mesoscope ROIs can be followed across imaging sessions.**
**A)** Reference-session average projections of mouse 846289 for each of its eight imaging planes (VISp, blue frames; VISl, red frames), with the outlines of the manually reviewed, accepted ROI footprints (yellow; count per plane in the title). Scale bar, 100 µm.
**B)** Two accepted cells per plane followed across the eight sessions shared by all planes (columns; the first column is the reference session). Each tile is a 40 × 40 pixel crop of the session's aligned average projection centered on the reference footprint, with the matched footprint outlined; the number in each tile is the calibrated match probability of that session's ROI to the reference ROI. Cells were chosen among those matched in every session, ranked by their lowest match probability.
**C)** Alignment quality by imaging depth across all 10 mesoscope mice. Points are per-animal means over that animal's retained sessions for one plane (one marker per animal); lines are across-animal means with animal-bootstrap 95% confidence intervals (10,000 resamples). Blue, masked normalized cross-correlation (NCC) between each rigidly aligned session and its plane reference; yellow, the same sessions before alignment; grey dashed, the same alignment procedure scored against the wrong plane's reference (median over wrong planes), i.e. the NCC obtained on different tissue. Sessions excluded by the registration review are listed in the committed provenance. The registration pipeline, the manual review, and the calibration of match probabilities are described in [community discussion #195](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/discussions/195); the committed intermediate and its provenance are in the [source snapshot](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/tree/main/figure_sources/data/mesoscope-registration).
:::

### SLAP imaging

The event-based glutamate QC analysis in [Figure 5](#fig-unit-extraction-plan) characterizes 2,540 extracted sources across 20 sessions from 8 mice. It separates event detection from amplitude measurement and summarizes each source by one continuous value, its median event amplitude in raw-noise SD. Across the 2,521 sources with a measurable noise floor, the median is 4.43 SD (interquartile range 3.98-5.07 SD), above the 2.5 SD median of detections on noise-only surrogates. Session medians range from 3.74 to 5.48 SD, and the two imaging paths are similar (DMD1, 4.41 SD; DMD2, 4.44 SD). One example raw trace and its individual footprint link detected events to a measured amplitude and a raw-noise reference band. Amplitudes describe the recorded traces, not cell identities, and are not a common preparation-quality scale across the two processing cohorts.

Bleaching and remaining cross-session stability analyses are still in progress.

## Receptive field analysis across modalities
The stimulus design enables receptive field (RF) mapping with local Gabor patches and Zebra noise in Neuropixels, mesoscope and SLAP2 recordings. Both stimuli gave well-localized RFs in all three modalities. However, for some units only the Zebra or Gabor stimulus detected a significant RF ([Fig. 8A,B](#fig-basic-stimuli-plan)). When both stimuli revealed a receptive field, the receptive field location was typically consistent between the two approaches.

Interestingly, the higher visual area LM was biased towards the Gabor stimulus. While in V1 almost the same number of units showed significant RFs for Gabors compared to Zebra (68% versus 67% for Neuropixels, and 42% versus 48% for mesoscope example sessions), in LM more units showed significant responses for Gabors (62% versuss 42% for Neuropixels, and 52% versus 31% for mesoscope) ([Fig. 8B](#fig-basic-stimuli-plan)). In contrast, for SLAP2, significant RFs were found mainly with Zebra noise (47% of apical ROIs and 41% of basal ROIs showed significant RFs with Zebra noise), while almost no ROIs responded significantly to the Gabor patches (<5% for apical, and none for basal). A possible explanation could be the higher stochasticity of synaptic release compared to action potential emission, which requires a higher number of trials for Gabor stimuli to detect significant receptive fields.

In line with previous work [@siegle2021survey], the analysis of RFs further revealed interesting differences between visual areas ([Fig. 8C](#fig-basic-stimuli-plan)). Units in V1 tend to have smaller RFs compared to units in LM, as well as a higher peak z-score for Gabors, and higher correlation with a Gabor filter in the Zebra analysis, consistent with a more reliable response to low-level visual features in V1. Moreover, both stimuli yielded similar spatial positions of RFs on the screen for both, Neuropixels and mesoscope, respectively. For SLAP2, the Zebra analysis further demonstrated that both, apical and basal synapses respond to a localized region in image space.
Overall, the Gabor and Zebra stimuli allow to characterize complementary aspects of RF properties, which can be integrated into the analysis of visual predictive processing.

:::{figure} ./images/figures/generated/receptive-fields.svg
:label: fig-basic-stimuli-plan
:alt: Three aligned modality columns showing Gabor and Zebra receptive-field maps, significance-overlap pie charts, and Gaussian-fit centre, area, and strength summaries for Neuropixels, mesoscope, and SLAP2 glutamate recordings.
:width: 100%

**Local Gabor patches and Zebra noise stimulus blocks enable receptive field characterization across recording modalities.**
**A)** Representative receptive field (RF) maps from the three modalities and three example units each (columns), shown for the local Gabor-patch stimulus (top row; z-scored response) and the Zebra-noise stimulus (bottom row; Pearson correlation). Frame color gives the unit's significance class, as in B: green, significant RF for both stimuli; red, Gabor only; blue, Zebra only (Benjamini-Hochberg-corrected q ≤ 0.05). Ellipses mark the one-σ contour of a 2D Gaussian fitted to maps that passed the significance test. Example units are from V1 layer 2/3 (Neuropixels), V1 plane at 150 µm depth (mesoscope) and synaptic glutamate traces from a V1 layer 2/3 pyramidal cell (SLAP2). The SLAP2 example session contained no Gabor-only unit (empty panel).
**B)** Fraction of units significant for the Gabor stimulus (red), the Zebra stimulus (blue), both (green), or neither (grey) (counts in parentheses) for one example session. Neuropixels and mesoscope are split by area (V1 vs LM). SLAP2 is split by dendritic compartment (DMD1, apical; DMD2, basal).
**C)** Properties of significant RFs by stimulus (rows) and modality (columns). Left: Gaussian-fit RF centers. Middle: RF area (one-σ area of fitted Gaussian). Right: peak response strength (|z| for Gabors; max |correlation| for Zebra). Boxes show median (with bootstrapp 95% CI) and interquartile range (IQR), whiskers extend to the most extreme data points within 1.5 × IQR of the box edge, and points beyond them indicate outliers. Brackets give two-sided permutation tests on the difference of medians (10,000 permutations; n.s., p > 0.05; * p < 0.05; ** p < 0.01; *** p < 0.001; not corrected for multiple comparisons). The number of units with significant RF per stimulus and group is indicated as n. Data are from example sessions ```ses-ecephys-830794-2026-01-26-12-02-05``` (Neuropixels), ```ses-multiplane-ophys-832700-2026-01-24-12-06-12``` (Mesoscope) and ```ses-829704-2025-12-18-10-57-36_image+ophys``` (SLAP2 glutamate).

Each column shows one session from Neuropixels, mesoscope calcium imaging, or
SLAP2 glutamate imaging, not the full released cohort. Maps use spikes for
Neuropixels, OASIS events for mesoscope, and green-channel OASIS events (Gabor)
or fluorescence changes, ΔF/F (Zebra), for SLAP2. Example map pairs are ordered
left to right as Zebra only, Gabor only, and both stimuli significant, with a
separate symmetric color scale shared across modalities for each stimulus.
Included populations are Neuropixels V1/LM (n = 240/151), mesoscope V1/LM
(n = 1,270/1,106), and SLAP2 DMD1 apical/DMD2 basal (n = 49/74).
Percentages are rounded; labels below 6% are omitted. Untested stimuli count
as not significant. Spatial points represent individual fits; blue denotes V1
or DMD1 and red denotes LM or DMD2. Single fits are shown as points.
Black error bars show bootstrap 95% confidence intervals of medians
(2,000 resamples). RF-area axes for paired comparisons are capped at 2,000 deg²;
statistics include all retained fits, including values above the displayed
range. Gabor-significant units with failed fits or centres beyond ±40° in
either coordinate are excluded from B and C; C omits other failed fits.
Data, exclusions, session identities, and analysis parameters are recorded in
the [committed source snapshot and provenance](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/tree/main/figure_sources/data/receptive-fields).
:::

### Receptive-field stability across sessions

The mesoscope cohort also allows receptive fields of the same cells to be compared across days. For the registered VISp and VISl ROIs of all 10 mice, a receptive-field map was estimated on each session from the local Gabor-patch responses and its center was tracked across sessions ([Supplementary Figure 8](#fig-mesoscope-rf-stability)). Because a single-day center estimate is noisy, displacement between two sessions was estimated from two independent temporal halves of each session, which removes the within-day noise contribution from the squared displacement, and only cell-days whose receptive field reproduced within the day (split-half correlation above a noise-only null; about 52% of cell-day pairs) were kept. Under this permissive gate, the across-animal mean squared displacement grows with the time between sessions, from approximately 10 deg² at 1–3 days to 24 deg² at 16–40 days in VISp (10 and 8 animals) and from 25 deg² to 63 deg² in VISl (9 and 7 animals), while the within-day noise reference stays flat ([Supplementary Figure 8A](#fig-mesoscope-rf-stability)). These are descriptive bin summaries whose animal composition changes across bins, not a paired trend or area-difference test. Example cells show the range of behaviour behind these averages: compact receptive fields whose center moves by a few degrees over weeks while the response to stimuli near the center is retained ([Supplementary Figure 8B](#fig-mesoscope-rf-stability)).

## Cell-type characterization

(fig-supp-optotagging-heatmaps)=
Optotagging and extracellular waveform structure provide complementary ways to characterize the Neuropixels populations. In the SST-targeted recordings, laser-evoked firing identifies putative optotagged units. [Figure 9](#fig-supp-wavemap) compares regional waveform maps and visual-cortex phenotypes; the optotagging response, overall yield, and anatomical yield serve as controls in [Supplementary Figure 5](#fig-supp-optotagging-anatomy). This functional identification is distinct from spike-sorting quality control and does not by itself describe a unit's response to a visual mismatch.

WaveMAP groups waveforms independently within six anatomical groups and places putative fast-spiking/PV-like and optotagged SST populations within that waveform space. [Figure 9](#fig-supp-wavemap) combines visual-cortex detail with all six regional embeddings; [Supplementary Figure 3](#fig-supp-wavemap-regions) retains the complete regional waveforms, and [Supplementary Figure 4](#fig-supp-wavemap-composition) shows class composition and enrichment. Waveform communities are not molecular cell identities, and community labels are not shared across regions. Together, these characterizations provide context for the cell-type comparisons in the following mismatch-response analysis. The figures retain their stated analysis-specific quality and tagging criteria, so their class counts should not be equated across analyses.

:::{iframe} ./interactive/wavemap-supplement.html
:label: fig-supp-wavemap
:width: 100%
:title: Regional waveform maps and visual-cortex waveform phenotypes
:placeholder: ./images/figures/generated/cell-type-characterization.svg

Regional waveform maps and visual-cortex waveform phenotypes.
**A,** Enlarged visual-cortex community mean waveforms,
baseline-subtracted and maximum-absolute-amplitude-normalized. The horizontal
axis is waveform sample index because per-unit sampling-rate metadata are
unavailable; the unverified 30 kHz fallback is not used as temporal calibration.
**B,** Saved regional embeddings for motor cortex (MO), prefrontal cortex (PFC),
visual cortex (VIS), striatum (STR), hippocampus (HPC), and thalamus (THAL),
covering 15,155 units across the six groups. Colors identify local communities;
embeddings are independently fitted, so distances and class numbers are not
identities shared between regions. The VIS map includes 1,894 units across
12 local waveform communities.
**C-E,** The same VIS coordinates with operational FS/PV-like, optotagged SST,
and SST-and-FS overlap highlighted, respectively: 148 units meet the FS criterion,
30 meet the SST criterion, and 10 meet both. The first two sets include the
overlap and are not mutually exclusive. FS/PV-like units have source waveform
duration <0.40 ms and firing rate >=10 Hz; SST units pass the contributed
short-latency and full-stimulus one-sided paired tests with within-session
Benjamini-Hochberg q<0.05 for both. This tagging analysis uses 5 Hz and 40 Hz
trains for the early response and all three protocols for the full response,
and differs from the yield criterion in Supplementary Figure 5B-D. These labels are not confirmed
transcriptomic identities. WaveMAP selection uses ISI-violations ratio <0.01,
presence ratio >0.9, amplitude cutoff <0.1, SNR >=3, and 210-sample waveforms;
its snapshot contains 22,878 QC-selected units from 59 sessions and 16 mice.
The excluded session, mouse 832691 on 2026-03-25, failed inventory QC because
of mouse stress. Regional comparisons and analysis-specific gates are detailed
in [Supplementary Figure 3](#fig-supp-wavemap-regions); embeddings and
classifications are not recomputed by the publication build.
:::

## Standard-oddball responsiveness across recording modalities

[Figure 10](#fig-standard-oddball-responses) illustrates standard-oddball
responsiveness across Neuropixels, mesoscope calcium imaging, and SLAP2 glutamate
imaging. Separate example sessions show trial variability and population time
courses; cohorts quantify two complementary comparisons. Q1 compares the deviant
with the immediately preceding expected standard using a paired, two-sided
Wilcoxon test. Q2 compares the same physical event in context and matched control
blocks using a two-sided Mann–Whitney test on baseline-subtracted responses.
The exploratory screen requires raw *p* < 0.05 and |MI| > 0.1; Both is the
intersection, allowing either sign. Q1 MI averages finite per-trial raw response
ratios; Q2 MI is the ratio of condition-mean baseline-subtracted responses.
Signed ratios are not clipped, and a Q2-nonsignificant source is not necessarily
visually unresponsive.

These are different animals, recordings and measurement types, not matched
neurons or a test of cross-modality sensitivity. Neuropixels measures sorted
spikes, mesoscope measures stored somatic ΔF/F, and SLAP2 measures optical
glutamate sources that may share a dendrite or cell. Cohort denominators are
eligible, jointly Q1/Q2-testable observations, not necessarily unique neurons.
The SLAP2 cohort contains only two source-verified standard sessions; twelve
legacy QC-labelled sessions lack a verified standard-block mapping and are
not treated as nonresponsive.

The interactive view selects modality, mismatch event, available area or DMD,
and population responsiveness. Four-event cohort statistics are available for
45°, 90°, motion halt and omission, with committed example-session time-course
populations for every event in all three modalities. Population filters retain frozen ordering
and do not recompute tests or alter cohort denominators. Interactive activity
aligns directly to native stimulus-table start times over −1.5 to +1.5 s;
the static figure retains its original window. The original
four-context Neuropixels analysis remains available in
[Supplementary Figure 6](#fig-neuropixels-event-responses).

:::{iframe} ./interactive/standard-oddball-explorer.html
:label: fig-standard-oddball-responses
:width: 100%
:title: Standard-oddball responsiveness across Neuropixels, mesoscope and SLAP2
:placeholder: ./images/figures/generated/standard-oddball-three-modality-dff-glutamate.svg

**90° standard-oddball responses across three recording modalities.**
The vertical Single Unit and All Units labels identify the first two rows.
The shared blue–white–red population legend uses each panel's native limits:
D, ±44 spikes/s; E, ±0.4% ΔF/F; F, ±1 arbitrary unit of glutamate change.
Signal values are not normalized across modalities.
**A–C,** Responsive and Q2-nonsignificant examples from Neuropixels
(mouse 830794, January 27, 2026), mesoscope (832700, January 30, 2026), and
SLAP2 (828408, November 18, 2025). Rows are chronological clean context trials:
34 for A/B and 28 for C. Neuropixels shows spike rasters and raw mean firing
rates (Hz); optical panels show baseline-subtracted trial heatmaps and
context/control means ± trial SEM in stored ΔF/F percent (B) or glutamate
arbitrary units (C). Controls retain 68 trials in A/B; SLAP2 DMD1/DMD2 retain
59/38, respectively. “Unresponsive” means Q2-nonsignificant, not absence of
visual activity.
**D–F,** Example-session context heatmaps include 203 eligible visual
Neuropixels SUA, 1,475 somatic mesoscope ROIs and 119 SLAP2 sources.
Neuropixels uses a causal 25-ms SDF with 5-ms bins; optical linear alignment
is display-only, and tests use native 500-ms windows. Frozen context-only
Rastermap orders are retained; F groups DMD1 (79 sources) above DMD2 (40).
Heatmaps are baseline-subtracted native signals, blue-negative/red-positive,
not z scores. Beneath, context (teal) and control (grey) curves show positive
joint responders (solid) and Q2-nonsignificant comparisons (dotted);
bands are across-source SEM, not across mice. D's dotted group is cortical.
Tan/grey shading marks actual preceding-standard/oddball presentations.
**G–I,** Q1/Q2/Both proportions pool eligible jointly testable observations,
including either MI sign: 13 Neuropixels sessions/13 mice, 20 mesoscope
sessions/10 mice, and two verified SLAP2 sessions/two mice. Minimum inclusion
is 20 QC-passing SUA per Neuropixels session/region or 20 eligible optical
sources per session/area or DMD, before testability filtering. G/H show
95% mouse-cluster bootstrap intervals. I shows DMD1/DMD2 with individual
mouse points and no bootstrap intervals; circles/squares identify mice
828408/829704. Optical observations are not necessarily independent neurons.
All SLAP2 selections use frozen glutamate High/Intermediate-SNR labels and
each DMD's own fully recorded trials, without bridging acquisition gaps.

Source-verified snapshots and extraction provenance are retained in the
[publication repository](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper),
with pinned assets from Dandisets
[001637](https://dandiarchive.org/dandiset/001637),
[001768](https://dandiarchive.org/dandiset/001768), and
[001424](https://dandiarchive.org/dandiset/001424).
These exploratory illustrations do not establish predictive computation
or cross-modality differences.
:::

The released local field potentials (LFP) offer a complementary population-level
view of the same events. [Supplementary Figure 7](#fig-supp-lfp-spectral-mi)
shows, across the Neuropixels mice, how LFP power changes with each standard-oddball
mismatch event, by area and frequency, relative to both the standard and the same
stimulus in the matched control block, and where these changes are reliable on
single trials.

## Behavioral data analysis across modalities

All three recording modalities include continuous raw behavioral videos together with synchronized running-wheel signals and stimulus-presentation intervals. [Figure 11](#fig-behavior-tracking) presents the available body or behavior, face, eye, and nose camera views for the Neuropixels, mesoscope, and SLAP2 examples, alongside their running profiles and stimulus state. The common timing information makes these records a behavioral context for the neural measurements, rather than a separate acquisition stream without alignment.

The released eye-camera videos, NWB-packaged pupil, corneal-reflection, and
eye-ellipse fits, and likely-blink flags support analyses of behavioral state
alongside neural mismatch responses. The representative SLAP2 eye fits are noisier
than those from the other modalities, motivating modality-specific quality control.
Alignment, quality control, and event-response
definitions are described in [Methods](#pupil-running-response-summaries);
the publication repository retains the corresponding extraction and analysis code.

:::{iframe} ./interactive/behavior-viewer.html
:label: fig-behavior-tracking
:width: 100%
:title: Synchronized behavior, locomotion, and visual stimuli across recording modalities
:placeholder: ./images/figures/generated/synchronized-behavior.svg

Synchronized behavior and running across recording modalities. **A–C,** Camera
views from representative Neuropixels (**A**), mesoscope (**B**), and SLAP2
(**C**) sessions, arranged as modality columns with available views in 2×2 grids.
Cells without a committed camera example are left blank. **D–F,** Complete-session running profiles
beneath the corresponding modality columns. Each column pairs its camera views
with the running profile from the same mouse and source
session. Neuropixels and mesoscope stills retain the common 8-second synchronized
excerpt selection; the SLAP2 stills are sampled at 600 seconds from the
full-session profile source. Five-second profile means share one time axis and
are shown on unshaded axes with dashed separators at measured block boundaries.
Labels match Figure 1D: C1 is the standard control before and after the context;
Context is the assigned mismatch block; C2, C3, and C4 are the sequential,
jitter, and open-loop controls; Movie and RF denote natural-movie and
receptive-field mapping blocks. **G,** Mean running speed in each protocol block for
Neuropixels, mesoscope, and SLAP2, compared on one shared cm/s axis. Each point is
one mouse after averaging its available complete sessions, and each bar is the
mean across mice for its modality; legend values report included mice.
Running calibration, synchronization, and camera-display processing are described
in [Methods](#recording-display-methods).
:::

# Usage Notes

(data-access)=
## Accessing the data and code

### Finding and opening recordings

Start with the [session inventory](#fig-recording-session-inventory) to select a
recording modality, mouse, session, and predictive-processing context. The public
DANDI collections are [001637 for Neuropixels](https://dandiarchive.org/dandiset/001637),
[001768 for mesoscope](https://dandiarchive.org/dandiset/001768), and
[001424 for SLAP2](https://dandiarchive.org/dandiset/001424). Each collection can be
browsed by asset path through the archive website. NWB files can be downloaded
for local analysis or opened remotely using the DANDI Python API, PyNWB, and an
HTTP-range-capable reader. Streaming avoids downloading the complete file in
advance; requesting large arrays still transfers the corresponding data.
Some raw movies, behavioral videos, and encoder files reside in public project
S3 storage rather than inside an NWB file. Use the source URLs and alignment
metadata recorded in the accompanying provenance manifests for these assets.

For reproducible reuse, record the Dandiset version, asset ID and path, source
URL, retrieval date, and checksum, together with the software revision and
analysis parameters. Prefer a published version where available; if using a
draft collection, retain the exact asset identifiers and checksums rather than
assuming its contents will remain unchanged. The publication's figure-source
manifests provide the pinned inputs used for its own analyses.

### Analysis notebooks and publication code

The [OpenScope Databook](https://alleninstitute.github.io/openscope_databook/)
provides worked tutorials for
[downloading](https://alleninstitute.github.io/openscope_databook/download-nwb),
[streaming](https://alleninstitute.github.io/openscope_databook/stream-nwb), and
reading NWB files, as well as examples for unit quality, stimulus-aligned
responses, optical signals, and behavior. Its P3 chapters cover
[Neuropixels](https://alleninstitute.github.io/openscope_databook/predictive-processing-ephys)
and [mesoscope](https://alleninstitute.github.io/openscope_databook/predictive-processing-ophys)
recordings. Notebook sources and environment instructions are available in the
[Databook repository](https://github.com/AllenInstitute/openscope_databook).

This publication's
[repository](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper)
contains the P3-specific extraction scripts, reusable analysis and figure code,
tests, and the manuscript. Cloud extractors in `scripts/` produce compact,
checksummed intermediates under `figure_sources/data/` and `figure_sources/media/`;
renderers in `src/openscope_p3_publication/` use those committed inputs to regenerate
the static and interactive figures offline. These display and summary snapshots
do not replace the full recordings in DANDI or S3. Follow the repository's
[README](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/blob/main/README.md)
and [contribution guide](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/blob/main/CONTRIBUTING.md)
for environment setup, source tracing, deliberate data refreshes, and validation.

### Repository workflow skills

For AI-assisted reuse, the repository includes three versioned workflow skills:
[prompting conventions](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/blob/main/.claude/skills/prompting-conventions/SKILL.md)
for defining a bounded task and its verification,
[shell safety](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/blob/main/.claude/skills/bash-safety/SKILL.md)
for avoiding unintended data loss, and
[skill authoring](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/blob/main/.claude/skills/authoring-skills/SKILL.md)
for adding reusable project guidance. Read these with the repository instructions
before asking an assistant to modify an analysis or regenerate assets. They
guide the workflow; modality-specific methods, scientific inclusion criteria,
and source-backed provenance still govern the analysis, and generated results
require scientific review.

(limitations)=
## Limitations

Experiments were conducted during passive viewing rather than an explicit mismatch-reporting task, limiting direct links between neural activity and perception. The modalities sample different cellular populations and measure different biological signals in separate animals; their response amplitudes and time courses are not directly interchangeable. Neuropixels units are not matched across acute recording sessions, and longitudinal imaging analyses require validated cell or source matching. The four-session Neuropixels example illustrates an analysis workflow in one mouse, not a population-wide estimate; generalization requires replication across animals and control of multiple comparisons.

Consecutive mismatches can interrupt the standard context needed to interpret
surprise. The committed [stimulus-schedule analysis](./figure_sources/data/mismatch-adjacency.json)
and [source provenance](./figure_sources/data/mismatch-adjacency.provenance.json),
derived from all 60 Neuropixels sessions in
[Dandiset 001637](https://dandiarchive.org/dandiset/001637/draft/files),
identify 13, 20, and 13 adjacent events among 140 mismatches in the standard-oddball,
sequence, and duration schedules, respectively. Adjacency means a deviant in the
preceding presentation for standard oddball and duration, or a substitution in
the preceding five-row sequence for sequence; counts are evaluated within blocks.
In the continuous sensorimotor context, 19 of 140 events occur less than the
intended 2 s after another mismatch, including 7 below 1 s and 2 below 0.5 s;
the shortest onset-to-onset interval is 0.450 s, leaving only 0.100 s between
the preceding 350 ms mismatch's offset and the next onset. Each context's
schedule was verified identical across its source sessions, so these counts
describe shared schedules rather than independent event sequences across mice.
Analyses requiring an established expectation should exclude these events or
explicitly account for recent mismatch history, rather than treating every
mismatch as an equivalent isolated violation.

## Data analysis plan

The companion review [@aizenbud2026neural] motivates three related analysis themes: what mismatch responses encode, how expectations differ from adaptation, and whether different predictive contexts recruit shared circuit mechanisms. The proposals below extend the descriptive analyses in this release; they are not additional completed results. Each should begin with modality-appropriate quality control, synchronized trial definitions, and matched-control comparisons. Confirmatory tests should specify response windows, inclusion criteria, and correction for multiple comparisons in advance, with effect sizes and uncertainty reported alongside significance. Unit selection and model training should be separated from held-out evaluation.

### Stimulus identity and novelty

Compare event-aligned spike rates or optical response traces between each mismatch and its matched control to distinguish stimulus-specific modulation from a response shared across unexpected events. Additive, multiplicative, and subtractive response models can be evaluated alongside null and adaptation-based alternatives using held-out predictive performance, rather than assigning a unique mechanism to the slope of a response scatter plot. Population decoding can test whether activity identifies the physical stimulus, the occurrence of any mismatch, or both. These comparisons should balance trial counts and sampled population sizes, quantify both enhancement and suppression, and report response magnitude, latency, and reliability. Optical event estimates should retain their distinction from directly measured spike times.

### Expectation, adaptation, and experience

Test whether responses depend on specific predictions about stimulus identity and timing or on the recent distribution of sensory inputs. Closed-loop versus open-loop sensorimotor comparisons should account for running state, while sequence analyses must acknowledge residual differences in stimulus history between structured and randomized controls. Responses to omissions and activity near expected stimulus times can constrain these alternatives without being treated as sufficient evidence for a particular mechanism. Duration analyses should examine the manipulated delay as well as the following stimulus. Trial-resolved response and population-state models can then assess changes with repeated exposure, controlling for behavioral fluctuations and recording drift before attributing those changes to learning.

### Shared and context-specific circuit mechanisms

Compare response prevalence, magnitude, and timing across contexts, anatomical areas, layers, and supported cell-type groups. Population analyses can assess whether stimulus and context information occupy aligned or distinct coding subspaces [@rule2020stable]. Neuropixels provides spike-timing resolution across distributed structures, while imaging contributes spatially resolved cellular and dendritic measurements; neither requires assuming that their signals are interchangeable. Longitudinal comparisons of individual cells or sources should be restricted to validated, registered imaging data, because acute Neuropixels insertions do not track the same units across days. Inference should account for units and sessions nested within animals, cohort order, and sampling differences rather than treating every source as an independent replicate. Finally, circuit models incorporating adaptation, excitation-inhibition balance, or predictive interactions can be tested against these joint constraints. Simulated data with known mechanisms can assess how well the proposed metrics distinguish alternatives, and held-out recordings can test whether model predictions generalize across animals and contexts.

# Conclusion

The OpenScope Predictive Processing Community Project brings four mismatch contexts into a shared experimental framework for studying neural responses across spatial scales. Neuropixels electrophysiology, mesoscope calcium imaging, and SLAP2 dendritic imaging provide complementary measurements of population activity and subcellular signals, accompanied by common control stimuli and synchronized behavioral records. Public NWB files, stimulus definitions, provenance records, and reproducible analysis code connect these measurements to their acquisition and processing history.

Together, these resources support tests of whether mismatch responses share computational principles across contexts and how those responses depend on stimulus history, behavioral state, and circuit location. The example analyses provide routes to selecting and characterizing candidate units, but do not by themselves establish which signals implement prediction or prediction-error computations. Such conclusions require matched controls, corrected statistical inference, and replication across animals while respecting modality-specific sampling and measurement limits. The release provides a common basis for these tests and for further community-developed analyses of predictive processing.

(fig-supp-neuropixels-recorded-trajectories)=
## Supplementary figures

:::{iframe} ./interactive/neuropixels-trajectories.html
:label: fig-supp-neuropixels-implant-trajectories
:title: Planned implant geometry and recorded Neuropixels trajectories
:placeholder: ./images/figures/generated/supplementary-neuropixels-implant-trajectories.svg
:enumerated: false
:width: 100%

**Supplementary Figure 1.** Planned implant geometry and recorded Neuropixels
trajectories. **A,** Six planned trajectories (A-F) through the Allen Mouse Brain
Common Coordinate Framework (CCF). **B,** Enlarged atlas structures intersected
by each planned trajectory across the full figure height. Probe letters retain
their source colors to match A; the structure table below is grayscale. **C,** Top view of
the implant with labeled probe-access holes. AP/ML coordinates relative to bregma
and hole diameters D1/D2 are given in [Methods](#neuropixels-implant-coordinates).
**D,** An oblique projection of recorded trajectories across the depth-shaded
CCF whole-brain surface, shown as a single recorded-brain view with rostral-left
oblique orientation selected for comparison with A. Line color in D denotes
the nominal probe port (A-F); anatomical direction markers and a calibrated
2 mm scale bar are retained. Trajectories extend laterally toward the L direction marker, matching the
stereotaxic mediolateral convention. Electrode coordinates and area annotations
come from Dandiset 001637; the semi-transparent brain surface is a 100-micrometer
mesh derived from the Allen CCF 2017 25-micrometer annotation volume. In total,
332 probe trajectories from 57 sessions and 16 mice had finite CCF coordinates.
Three of the 60 source sessions are excluded because their NWB electrode tables
lack `x`, `y`, and `z` coordinates.
:::

:::{figure} ./images/figures/generated/supplementary-recording-hardware.svg
:label: fig-multimodal-pipelines
:alt: Three recording-modality rows showing rig geometry and head-fixed mouse platforms from the original hardware PowerPoint.
:enumerated: false
:width: 100%

**Supplementary Figure 2.** Multimodal recording hardware. Rows compare Neuropixels electrophysiology, mesoscope two-photon calcium imaging, and SLAP2 dendritic imaging. Columns show each rig geometry and the corresponding head-fixed mouse platform. The six source images are extracted from the editable hardware PowerPoint; targeting diagrams are shown with their matching neural data in [Figure 3](#fig-aligned-neural-signals).
:::

:::{figure} ./images/figures/generated/supplementary-wavemap-regions.svg
:label: fig-supp-wavemap-regions
:enumerated: false
:alt: Six regional WaveMAP embeddings paired with their matching colored community mean waveforms.
:width: 100%

**Supplementary Figure 3.** Regional waveform communities and mean waveforms.
**A-F,** Saved embeddings paired with matching community mean waveforms for motor
cortex (MO), prefrontal cortex (PFC), visual cortex (VIS), striatum (STR),
hippocampus (HPC), and thalamus (THAL), respectively. Each pair uses a compact
horizontal layout with its community legend to the right. Colors identify local
communities within a region and match between its embedding and waveform plot;
class numbers, colors, and embedding distances are not identities shared between
regions. Waveforms are baseline-subtracted and maximum-absolute-amplitude-normalized;
the horizontal axis is waveform sample index, not an inferred time calibration.
The six groups contain 15,155 displayed units from the 22,878-unit, 59-session,
16-mouse snapshot. Selection thresholds are defined in [Figure 9](#fig-supp-wavemap).
Regional FS/SST overlays and the different optotagging-yield criterion are shown
in [Supplementary Figure 5](#fig-supp-optotagging-anatomy). The excluded
mouse-832691 session (2026-03-25) failed inventory QC because of mouse stress.
Plots are regenerated offline from the checksummed Dandiset 001637 snapshot and
provenance; embeddings, communities, and scientific values are not refitted.
:::

:::{figure} ./images/figures/generated/supplementary-wavemap-composition.svg
:label: fig-supp-wavemap-composition
:enumerated: false
:alt: Session-normalized waveform-community composition and log2 enrichment by predictive context in six anatomical groups.
:width: 100%

**Supplementary Figure 4.** Waveform-community composition across predictive
contexts, with A and B arranged side by side. **A,** Session-normalized within-region class composition; the shared
scale is 0-20% of units per class. **B,** Log2 enrichment relative to the saved
regional baseline, with a shared scale from -1 to +1. Rows identify local
waveform communities and columns identify the four predictive contexts. Each
contributing session is weighted equally within a context; missing classes are
assigned zero within an observed session-region block. Region names, selected
population, quality gates, and source provenance match
[Supplementary Figure 3](#fig-supp-wavemap-regions). These panels describe sampling
composition, not changes in identities of longitudinally tracked neurons or
evidence of context-dependent cell-type conversion. Saved summary values are
not recomputed by the publication build.
:::

:::{iframe} ./interactive/optotagging-heatmaps.html
:label: fig-supp-optotagging-anatomy
:enumerated: false
:width: 100%
:title: Optotagging controls, anatomical yield, and regional waveform phenotype overlays
:placeholder: ./images/figures/generated/supplementary-cell-type-validation.svg

**Supplementary Figure 5.** Optotagging controls, anatomical yield, and regional
waveform phenotypes. **A,** The 5 Hz response from `ecephys_830851_2026-03-19_10-49-11`;
five teal marks denote the exact 10 ms laser pulses. Rows are ordered from highest
to lowest mean baseline z score inside the exact laser pulses, with units having
a silent baseline last; blue-to-red color denotes negative-to-positive baseline
z score. **B,** Overall optotagged-cell yield across all 60 source sessions.
Gray dots denote individual sessions and the teal line denotes the mean.
**C,** Yield by Allen major parent area. **D,** The 18 structures with the
highest mean yield, arranged as ranks 1-9 and 10-18 on one shared scale;
all 104 structure distributions remain in the source snapshot.
Gray dots denote individual sessions and teal bars or lines denote
means. Area-level means include only sessions sampling that area, with the
contributing session count shown as *n*. A unit counts as putatively optotagged
when its 5 Hz pulse-train response has *p* < 0.05 and modulation index > 0.1,
matching B rather than the separate WaveMAP tagging
criterion. Data come from the public draft of
[Dandiset 001637](https://dandiarchive.org/dandiset/001637/draft/files), retrieved
October 9, 2026. The same 60 source sessions are analyzed despite NWB re-uploading
and changed asset IDs. **E,** Operational FS/PV-like, optotagged SST, and SST-and-FS overlap on the saved
embeddings for motor cortex, prefrontal cortex, visual cortex, striatum,
hippocampus, and thalamus. All 15,155 displayed units have tagging results;
1,134 meet the FS criterion, 225 the SST criterion, and 35 both. These sets
overlap and are not confirmed transcriptomic identities. FS/PV-like units have
source waveform duration <0.40 ms and firing rate >=10 Hz; SST units pass
short-latency and full-stimulus one-sided paired tests, with within-session
Benjamini-Hochberg q<0.05 for both. This criterion uses 5 Hz and 40 Hz trains for
the early response and all three protocols for the full response, and differs
from B-D. WaveMAP selection uses ISI-violations ratio <0.01, presence ratio >0.9,
amplitude cutoff <0.1, SNR >=3, and 210-sample waveforms. Community identities
and embedding distances are not shared across regions. The selected population
and mouse-stress session exclusion match the regional waveform supplement.
:::

# Supplementary Figure 6: Neuropixels mismatch responses across predictive contexts

[Supplementary Figure 6](#fig-neuropixels-event-responses) illustrates how the released
Neuropixels recordings can be used to identify candidate mismatch-responsive
units. Four public sessions from mouse 830794 provide one example of each
predictive context. Panel A summarizes responsive fractions and
mismatch-minus-control firing rates by area and event; panel B shows unit-level
mismatch-minus-control time courses and mean mismatch and control responses
for one event per context.
These are distinct unit populations from separate acute insertions, not the
same neurons followed across contexts.

Selection for further analysis starts with spike-sorting quality control and valid, sufficiently sampled trials, followed by two complementary comparisons: the mismatch against the preceding expected stimulus or ongoing optic flow (Q1), and against the same physical event in its matched control block (Q2). Response magnitude, sign, and time course then help characterize the selected units. The current uncorrected screen is exploratory; quantitative claims should use the released multiple-comparison-corrected *q* values and retain the context-specific qualifications below. Responsiveness alone does not establish a neuron's role in predictive computation.

Mismatch events are not always preceded by the standard context they violate.
Analyses that require an established standard context should exclude consecutive
mismatches, as discussed in [Limitations](#limitations).

Sensorimotor mismatches additionally require the animal to be running, because the decoupled optic flow is generated by locomotion. Trial-level running-speed and minimum-trial inclusion rules are described in [Methods](#sensorimotor-running-inclusion).

### Defining responsiveness per mismatch event

A mismatch is only surprising relative to the expectation it violates, and that expectation is built differently in each context. Responsiveness is therefore defined per context rather than against a single common baseline, and each definition compares the deviant with the most recent instance of the stimulus it replaced, in the same block and the same unit.

| Context | Test window | Comparison window | Baseline |
|---|---|---|---|
| Standard oddball | deviant presentation, row *i* | preceding expected standard, row *i−1* | preceding interstimulus interval |
| Sequence | substituted element three, row *i* | element three of the previous sequence, row *i−5*, at −1.3345 s | grey inter-sequence interval, row *i−3* |
| Duration | post-delay stimulus, row *i* | pre-delay stimulus, row *i−1* | standard interstimulus interval, row *i−2* stop to row *i−1* start |
| Sensorimotor | mismatch window | 343 ms immediately preceding event onset | the same 343 ms window |

Sensorimotor has no preceding trial to compare against, because closed-loop optic flow is continuous; its comparison is the immediately preceding flow. Duration additionally tests the epoch the manipulation actually changes: firing during the violated delay, from row *i−1* `stop_time` to row *i* `start_time`, against firing during a standard delay in the same trial, from row *i−2* `stop_time` to row *i−1* `start_time`. Because deviant delays of 150, 500, and 1000 ms give windows of unequal length, rates rather than counts are compared.

Two questions are asked of every unit at every event. **Q1** asks whether the unit is driven differently by the mismatch than by the most recent expected instance in the same block, using a paired Wilcoxon signed-rank test across trials. Both members of a pair subtract the same per-trial baseline, so the paired difference cancels it: the Q1 *p* value is identical with and without baseline subtraction, and only the modulation index differs. **Q2** asks whether the mismatch response differs from the same
physical event in the matched control block, using a two-sided Mann-Whitney *U* test; trial counts differ between blocks and the blocks are recorded at different times, so this comparison cannot be paired. Both tests are two-sided, because a mismatch can reduce firing rather than increase it: across the four contexts 44% of responsive unit-event pairs are suppressed, ranging from 40% in the sensorimotor context to 58% in the duration context. The modulation index is the trial-wise mean of (test − comparison)/(test + comparison), matching the convention used for SST optotagging elsewhere in this release.

A unit counts as responsive at an event when *p* < 0.05 and the absolute modulation index exceeds 0.1. Mismatches preceded by another mismatch are excluded, because their comparison window is not an expected stimulus; for sequence, the whole previous sequence must be free of substitutions. Sensorimotor trials are additionally required to have mean forward speed of at least 5 cm/s in both the pre-event and mismatch windows, and to fall at least 2 s after any other mismatch.

The sequence context needs two further departures, both forced by the structure of its control block. Control block C2 is contiguous — its inter-row gap has median, minimum, and maximum all 0.0 ms across its entire 298 s — so it contains no blank period to serve as a baseline, and applying the sequence rule to it lands on an arbitrary drifting grating. Sequence control baselines are therefore borrowed from the 333.6 ms blank interstimulus intervals of the control block C1 repeat that ends 0.3 s before C2 begins, sampled evenly across that repeat, one per trial. C2 also presents single gratings in random order, so away from the aligned event its trace averages over an arbitrary draw of fourteen orientations and carries no sequence structure: the context trace holds 0.249 Hz of power at the 1.3345 s sequence period against the control trace's 0.048 Hz, itself no greater than the control's 0.047 Hz at the element period. The sequence control curve is consequently plotted only inside the two shaded windows, matched on stimulus in each: the same deviant against the substituted element on the right, and a single 0° grating, 70 trials, against element three of the previous sequence on the left. That 0° alignment exists for display only and enters no test — the statistics compare the context block's own two windows, and the mismatch window across blocks. This matches the stimulus but not its history: element three in the context block follows a fixed 90°–45° transition while C2's matched row follows a random orientation, so the sequence Q2 contrast conflates the violation of an established expectation with the difference in immediate stimulus history. Matching the transition is not possible, because C2's 980 single-grating rows spread over fourteen orientations and any specific ordered transition occurs four to five times by chance.

Reported *p* values are uncorrected, with the chance expectation displayed alongside every count so the noise floor is always visible. Benjamini-Hochberg values over each units-by-event family are computed and released beside every *p* value. The uncorrected screen is weak on this data and should be treated as exploratory: measured over QC-passing units the responsive fraction runs 0.6 to 7.1 times the 5% chance level with a median of 3.1, implying a false-discovery proportion of roughly 14 to 38 percent across the twelve non-duration events. The three duration delay events sit at or below chance — the 500 ms delay finds 49 units where chance alone predicts 85 — and at none of the three does a single unit survive correction. Correction removes 26 to 58 percent of the nominal survivors at the other thirteen events, so it is not cosmetic; quantitative claims should use the released *q* values.

:::{iframe} ./interactive/neuropixels-event-responses.html
:label: fig-neuropixels-event-responses
:enumerated: false
:width: 100%
:title: Supplementary Figure 6. Neuropixels mismatch responses by context, area, and unit
:placeholder: ./images/figures/generated/figure-10-neuropixels-event-responses.svg

**Supplementary Figure 6.** Neuropixels mismatch responses by predictive-processing context, anatomical area, and sorted unit. Four public sessions from mouse 830794 provide one standard-oddball, sensorimotor, sequence, and duration context block. Each recording used a new acute insertion: units are distinct across sessions and are not longitudinally matched neurons. Of 12,968 sorted units, 8,093 passed the manuscript QC thresholds of ISI-violations ratio <0.5, presence ratio >0.8, and amplitude cutoff <0.1. Responses are expressed as spike-density functions (SDFs; spikes/s); preprocessing, matching, phenotype definitions, and display normalization are described in [Methods](#neuropixels-response-summaries).

**A,** Two matrices share the same 32 frontal, visual, hippocampal, and thalamic
areas, each with at least 10 tested units in at least eight of the 16 events,
and the same 16 events. The left matrix shows responsive fractions under the
exploratory, uncorrected screen, with the 5% chance level marked; the right shows
mean response-window firing rate, mismatch minus matched control. Cells are
hatched, not shaded, where fewer than 10 units were tested. **B,** For one event
per context, heatmaps show mismatch-minus-control SDFs for Q1-responsive,
QC-passing MUA and SUA units above 1 Hz in anatomical order. Rows are selected
on the statistical test rather than on the plotted effect; when more than 150
units qualify, evenly spaced rows are displayed and both counts are reported.
Baseline-subtracted population traces appear below. Solid teal traces denote
mismatch responses and dashed gray traces denote matched controls, with
across-neuron SEM bands.

Data come from the public draft of
[Dandiset 001637](https://dandiarchive.org/dandiset/001637/draft/files), with
pinned asset IDs and checksums retained in provenance. Context-specific response
definitions, exclusions, and multiple-comparison qualifications are given in the
accompanying text.
:::

# Supplementary Figure 7: LFP power changes evoked by mismatch events

[Supplementary Figure 7](#fig-supp-lfp-spectral-mi) asks how the LFP power spectrum
changes when a standard-oddball mismatch event occurs, in which areas and at which
frequencies, and whether the change is consistent enough to distinguish single
trials. It uses the LFP series (`/processing/ecephys/LFP`) of the 15 standard-oddball
Neuropixels sessions in the public draft of Dandiset 001637, one per mouse.

For each mouse, up to 10 LFP channels were sampled at random from each main area,
assigned from the CCF location of each channel's electrode. Each trial contributed a
1 s chunk centred on the stimulus, multiplied by a Gaussian taper whose full width at
half maximum equals the median standard duration of the session (about 0.34 s), so
that neighbouring presentations do not leak in. Power was averaged into 50
log-spaced bins from 4 to 100 Hz and over each area's channels. Each event type
contributed 35 trials, and up to 400 standards were used, excluding the two
presentations after any deviant. Matched-control trials are the presentations of
the same stimulus in Control block 1 (`BlockType` `standard_control`), where the
same gratings, halts and omissions appear in random order with the same timing:
the same trial type and, for gratings, the same orientation and drift direction,
up to 70 per stimulus, pooled from the two repetitions of the block before and
after the mismatch block.

For each mouse, area and frequency, the power difference (dB) between the event
and its reference was averaged over 20 redraws with equal numbers of trials in the
two classes, and then across mice. Whether a difference is reliable on single trials
was assessed with the mutual information (MI) between log power and trial identity,
estimated on the same balanced draws with Gaussian-copula MI [@ince2017gcmi] and
corrected for bias by subtracting the mean MI of 200 label shuffles. MI is 0 when
single-trial power has the same distribution for the two kinds of trial and grows
as the distributions separate; for Gaussian distributions, 0.04, 0.16 and 0.5 bits
correspond to d′ of 0.5, 1 and 2. Across mice, MI > 0 was tested with a one-sided
Wilcoxon signed-rank test, with Benjamini–Hochberg correction across all
area × frequency cells of each event and contrast; areas recorded in fewer than six
mice were not tested. The figure shows the power differences and marks the cells
that pass this test.

Event versus standard mixes several effects that need no prediction: the deviant
is a different stimulus, which drives differently tuned neurons, and the standard
is adapted by repetition. Comparing each event with the same stimulus in the
control block holds the stimulus constant, and comparing the standard with its
control isolates adaptation, following the decomposition into prediction error and
repetition suppression of [@parras2017prediction]. Control blocks are recorded at a
different time in the session, so slow changes of state can also contribute. In V1,
LM and LGN, the 45° and 90° deviants carry more 20–35 Hz power than the standard
(**D**) but not reliably more than the same gratings in the control block (**E**),
whereas the standard has less power than its own control in V1 (**E**, right). The
deviant–standard difference in this band therefore mostly reflects adaptation of the
frequent standard, not a response specific to deviance. These analyses are
exploratory and descriptive.

:::{figure} ./images/figures/generated/supplementary-lfp-spectral-mi.svg
:label: fig-supp-lfp-spectral-mi
:enumerated: false
:alt: Top row, an example V1 LFP trace with its spectrogram and two plots of V1 power spectra; below, two rows of heatmaps of power differences by brain area and frequency, one column per mismatch event, red for more and blue for less power, with white dots on cells that are significant across mice.
:width: 100%

**Supplementary Figure 7.** Changes in LFP power evoked by standard-oddball
mismatch events. **A,** Example V1 trial for the 45° orientation deviant: LFP low-passed
at 100 Hz and aligned to stimulus onset (shading: standards blue, deviant in its
colour), above the Morlet spectrogram averaged over 15 trials of the same
event on the same channel (dB relative to the median over time). The example is
chosen by a fixed rule: the band is half an octave around the frequency where
single-trial discriminability (MI) in V1 peaks across mice (dotted lines), the
channel is the V1 channel with the largest effect in that band in each mouse, the
mouse is the one at the 75th percentile of that effect, and the trial is the one at
the 80th percentile of band power among windows holding no other deviant
(mouse 820454, a layer 2/3 channel, 22–32 Hz). **B,** V1 power spectrum of the
standard and each event, mean ± SEM
across 15 mice. **C,** V1 spectra of the standard and the 45° orientation deviant
(solid) next to the same stimuli in the control block (dashed), mean ± SEM across
mice. **D,** Power difference (dB), each event minus the standard, per area
(recorded in at least three mice) and frequency (4–100 Hz, 50 log-spaced bins); red
is more and blue less power on event trials. **E,** The same, each event minus the
same stimulus in the control block, plus the standard minus its control
(adaptation). In **D** and **E**, dots mark cells where single-trial power reliably
distinguishes the event from its reference across mice (MI > 0; one-sided Wilcoxon
signed-rank test, Benjamini–Hochberg *q* < 0.05); grey cells were not recorded.
Data come from the public draft of
[Dandiset 001637](https://dandiarchive.org/dandiset/001637/draft/files), with the
pinned asset identifiers and checksums in
`figure_sources/data/lfp-spectral-mi-standard.provenance.json`. The analysis
notebook `figure_sources/python/lfp_spectral_mi.ipynb` computes every value and
exports the plotted data to `figure_sources/data/lfp-spectral-mi-standard.json`,
from which the figure is drawn.
:::

:::{figure} ./images/figures/generated/mesoscope-rf-stability.svg
:label: fig-mesoscope-rf-stability
:enumerated: false
:alt: Squared receptive-field center displacement against days between sessions for VISp and VISl, and three example VISl cells with position rasters, daily receptive-field maps, and near-center responses across eight sessions.
:width: 100%

**Supplementary Figure 8.** **Receptive-field centers of registered mesoscope ROIs drift slowly over weeks.**
**A)** Cross-validated squared displacement of the receptive-field (RF) center between pairs of sessions (blue) against the number of days between them, for VISp (left) and VISl (right); grey dashed, the within-day noise reference (squared distance between the two half-session centers, averaged over the two sessions). Session pairs are binned by days apart (bin ranges and number of contributing animals above each panel; x position is the median days apart in the bin). Points are animal means over all gated cell pairs in the bin (one marker per animal); lines are across-animal means with animal-bootstrap 95% confidence intervals (10,000 resamples). Only cell-days whose odd- and even-presentation RF maps correlated above the 75th percentile of a smoothed-noise null (r > 0.15) on both days enter the estimate (51.6% of finite pairs; 10 mice).
**B)** Three VISl ROIs of mouse 843000 (plane VISl_5) across eight sessions over 17 days. Top of each block: repeat-averaged, baseline-subtracted dF/F per stimulus position (81 positions sorted by azimuth block, then elevation; rows are sessions, each scaled to its own 99.5th percentile) with that session's within-day split-half reliability r; red triangles mark the daily RF center. Middle: the daily RF map (mean of six temporal-partition maps, rectified at zero, shared color scale within a cell) with its center (triangle) and the center coordinates in degrees. Bottom: mean ± 95% CI of the standardized dF/F response to presentations within 15° of that day's RF center (grey band, stimulus on; n, trials). The RF estimator, the reliability gate, the cross-validated displacement estimator, and additional example cells are described in [community discussion #195](https://github.com/AllenNeuralDynamics/openscope-community-predictive-processing/discussions/195); the committed per-pair table, example-cell arrays, and provenance are in the [source snapshot](https://github.com/AllenNeuralDynamics/openscope_p3_data_release_paper/tree/main/figure_sources/data/mesoscope-rf-stability).
:::

# Supplementary Text 1: Published oddball paradigms and sampling ranges

[Supplementary Table 1](#table-supplementary-oddball-studies) compares five published visual oddball paradigms with respect to stimulus design, timing, sample size, recording method, statistical test, habituation, and sampling.

:::{iframe} ./interactive/literature-comparison.html
:label: table-supplementary-oddball-studies
:enumerated: false
:width: 100%
:title: Supplementary Table 1. Published oddball paradigms and sampling parameters.

**Supplementary Table 1.** Stimulus design, timing, sample size, recording method,
statistical test, habituation, and sampling parameters for five published visual
oddball paradigms. Each column describes one study; rows identify the compared
parameters.
:::

The paradigms span visuomotor decoupling and local or global deviations in visual sequences. Three studies used two-photon calcium imaging, one used local field potentials, and one used Neuropixels recordings.

Reported oddball probabilities ranged from 0.07 to 0.20, the reported number of oddball repeats required ranged from 10 to 144, and session durations ranged from 6 minutes to 2 hours. This comparison informed the mismatch repeat count and session duration used in the present dataset; differences in stimuli, response definitions, and significance tests should be considered when comparing responsive-neuron fractions across studies.

# Glossary

:::{dropdown} Terms and abbreviations

Abbreviations indicate the relevant modality:

*meso* = mesoscopic 2-photon Ca2+-imaging

*ephys* = electro-physiology (neurophysiology) using Neuropixels probes

ophys = optical-physiology using any *in vivo* fluorescence imaging technique

*slap2 =* SLAP2 glutamate vesicle imaging

**ROI** (*slap2*): Region of interest: a localized candidate location of a synaptic spine.

**(Single) Unit** (*ephys*)**:** A candidate for an isolated single neuron.

**Receptive Field** (*meso*/*ephys*/*slap2*): A region of sensory (here: visual) space where an isolated stimulus evokes a neuronal response (either increases or decreases neuronal activity).

**Orientation Tuning** (*meso*/*ephys*/*slap2*): The selective response of visual neurons to edges or bars at particular angles.

**NWB:** Neurodata Without Borders. Standardized file format specification that stores neuronal physiology data. Used to store data for all modalities in this work.

**DANDI**: The DANDI Archive (Distributed Archives for Neurophysiology Data Integration) is a public repository supported by the US BRAIN Initiative. It allows scientists to store, publish, and access cellular neurophysiology data, such as electrophysiology, optical physiology, and behavioral time-series.
:::
