import { useCallback, useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { generateRoadmap, getMyRoadmap, listRoadmaps } from '../services/roadmapService'
import { errorMessage } from '../utils/labels'
import { pickRoadmap, saveActiveCareer } from '../utils/activeCareer'
import StateMessage from '../components/StateMessage'
import CareerOverview from '../components/journey/CareerOverview'
import CareerPicker from '../components/journey/CareerPicker'
import ConfirmDialog from '../components/journey/ConfirmDialog'
import DiscoverView from '../components/journey/DiscoverView'
import RoadmapView from '../components/journey/RoadmapView'
import SkillCheck from '../components/journey/SkillCheck'
import StartView from '../components/journey/StartView'
import useLoad from '../components/journey/useLoad'
import '../components/journey/journey.css'

/**
 * Discovery, skill check and roadmap in one flow. The screen lives in the URL
 * (?view=...&careerId=...) so the browser's back button works.
 */
export default function PersonalizedRoadmapPage() {
  const { user } = useAuth()
  const [params, setParams] = useSearchParams()
  const view = params.get('view')
  const careerId = Number(params.get('careerId')) || null

  const saved = useLoad(listRoadmaps, 'roadmaps', 'Your roadmaps could not be loaded.')
  // Summaries returned by a build supersede the first load.
  const [refreshed, setRefreshed] = useState(null)
  const summaries = refreshed || saved.data || []

  const [roadmap, setRoadmap] = useState(null)
  const [mapError, setMapError] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [building, setBuilding] = useState(false)
  const [buildError, setBuildError] = useState(null)
  const [confirm, setConfirm] = useState(null)

  const hasRoadmap = (id) => summaries.some((s) => s.careerId === id)
  const preferred = pickRoadmap(summaries, user?.id)

  // Without an explicit view, show the most useful screen for this learner.
  const screen = view
    || (careerId ? (hasRoadmap(careerId) ? 'map' : 'career') : (preferred ? 'map' : 'start'))
  const mapCareerId = screen === 'map' ? careerId || preferred?.careerId || null : null

  const go = useCallback((next, id) => {
    setBuildError(null)
    setParams(id ? { view: next, careerId: String(id) } : { view: next })
    window.scrollTo({ top: 0 })
  }, [setParams])

  const roadmapLoaded = roadmap?.careerId === mapCareerId

  useEffect(() => {
    if (!mapCareerId) return undefined
    let cancelled = false
    setMapError(null)
    // Always re-read: progress changes while the learner is inside courses.
    getMyRoadmap(mapCareerId)
      .then((data) => {
        if (cancelled) return
        setRoadmap(data)
        saveActiveCareer(user?.id, { id: data.careerId, name: data.careerName, title: data.careerName })
      })
      .catch((err) => !cancelled && setMapError(errorMessage(err, 'This roadmap could not be loaded.')))
    return () => {
      cancelled = true
    }
  }, [mapCareerId, attempt, user?.id])

  const build = async (id, { confirmed = false, track } = {}) => {
    setBuilding(true)
    setBuildError(null)
    try {
      const data = await generateRoadmap(id, confirmed, track)
      setRoadmap(data)
      saveActiveCareer(user?.id, { id: data.careerId, name: data.careerName, title: data.careerName })
      setRefreshed(await listRoadmaps().catch(() => null))
      go('map', id)
    } catch (err) {
      if (err.response?.status === 409 && err.response.data?.needsConfirmation) {
        setConfirm({ id, track, reason: err.response.data.reason, message: err.response.data.message })
      } else {
        setBuildError(errorMessage(err, 'The roadmap could not be built. Try again.'))
      }
    } finally {
      setBuilding(false)
    }
  }

  const renderScreen = () => {
    if (saved.loading) return <StateMessage kind="loading" title="Loading your journey" />
    if (saved.error) {
      return (
        <StateMessage
          kind="error"
          title="Your journey did not load"
          action={<button type="button" className="btn btn--primary" onClick={saved.retry}>Try again</button>}
        >
          {saved.error}
        </StateMessage>
      )
    }

    const openPreferred = () => go('map', preferred?.careerId)

    if (screen === 'discover') {
      return <DiscoverView onExit={() => go('start')} onBrowse={() => go('careers')} onOpenCareer={(id) => go('career', id)} />
    }
    if (screen === 'careers') {
      return <CareerPicker onBack={() => go('start')} onOpenCareer={(id) => go('career', id)} />
    }
    if (screen === 'career' && careerId) {
      return (
        <CareerOverview
          key={careerId}
          careerId={careerId}
          hasRoadmap={hasRoadmap(careerId)}
          busy={building}
          onBack={() => go('careers')}
          onCheckSkills={() => go('quiz', careerId)}
          onBuild={() => build(careerId)}
          onOpenRoadmap={() => go('map', careerId)}
        />
      )
    }
    if (screen === 'quiz' && careerId) {
      return (
        <SkillCheck
          key={careerId}
          careerId={careerId}
          busy={building}
          onExit={() => go(hasRoadmap(careerId) ? 'map' : 'career', careerId)}
          onBuild={() => build(careerId)}
        />
      )
    }
    if (screen === 'map' && mapCareerId) {
      if (mapError) {
        return (
          <StateMessage
            kind="error"
            title="Roadmap did not load"
            action={<button type="button" className="btn btn--primary" onClick={() => setAttempt((n) => n + 1)}>Try again</button>}
          >
            {mapError}
          </StateMessage>
        )
      }
      if (!roadmapLoaded) return <StateMessage kind="loading" title="Loading your roadmap" />
      if (!roadmap.items?.length && !hasRoadmap(mapCareerId)) {
        return (
          <StateMessage
            title={`No ${roadmap.careerName} roadmap yet`}
            action={<button type="button" className="btn btn--primary" onClick={() => go('career', mapCareerId)}>Start this career</button>}
          >
            Check your skills first, or build it straight away.
          </StateMessage>
        )
      }
      return (
        <RoadmapView
          key={`${roadmap.careerId}-${roadmap.selectedTrack}`}
          roadmap={roadmap}
          summaries={summaries}
          busy={building}
          onSwitchTrack={(track) => build(mapCareerId, { track })}
          onRebuild={() => build(mapCareerId)}
          onCheckSkills={() => go('quiz', mapCareerId)}
          onOpenRoadmap={(id) => go('map', id)}
          onNewCareer={() => go('start')}
        />
      )
    }
    return (
      <StartView
        hasRoadmap={summaries.length > 0}
        onDiscover={() => go('discover')}
        onBrowse={() => go('careers')}
        onOpenRoadmap={openPreferred}
      />
    )
  }

  return (
    <main className="journey">
      {buildError && <p className="notice notice--danger journey__alert" role="alert">{buildError}</p>}
      {renderScreen()}

      {building && (
        <div className="journey__building" role="status">
          <div className="card">
            <div className="spinner" />
            <p>Building your roadmap</p>
          </div>
        </div>
      )}

      {confirm && (
        <ConfirmDialog
          title={confirm.reason === 'REPLACE' ? 'Replace a roadmap?' : 'Start a second roadmap?'}
          message={confirm.message}
          confirmLabel={confirm.reason === 'REPLACE' ? 'Replace it' : 'Build second roadmap'}
          onCancel={() => setConfirm(null)}
          onConfirm={() => {
            setConfirm(null)
            build(confirm.id, { confirmed: true, track: confirm.track })
          }}
        />
      )}
    </main>
  )
}
